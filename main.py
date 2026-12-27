from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///skillset.db"
db = SQLAlchemy(app)


class Info(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    Name = db.Column(db.String(50), nullable=False)
    Age = db.Column(db.Integer, nullable=False)
    Occupation = db.Column(db.String(50), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "Name": self.Name,
            "Age": self.Age,
            "Occupation": self.Occupation,
        }


with app.app_context():
    db.create_all()


def validate_data(data, require_all=False):
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    fields = ("Name", "Age", "Occupation")

    if require_all and any(field not in data for field in fields):
        return "Name, Age, and Occupation are required"

    for field in ("Name", "Occupation"):
        if field in data:
            value = data[field]
            if (
                not isinstance(value, str)
                or not value.strip()
                or len(value) > 50
            ):
                return f"{field} must be a non-empty string of at most 50 characters"

    if "Age" in data:
        if type(data["Age"]) is not int or data["Age"] < 0:
            return "Age must be a non-negative integer"

    return None


@app.route("/")
def home():
    return jsonify({"message": "Welcome to Skill SET API"})


@app.route("/Info/<int:Info_id>", methods=["GET"])
def get_Info(Info_id):
    info = db.session.get(Info, Info_id)

    if info is None:
        return jsonify({"error": "Info not found"}), 404

    return jsonify(info.to_dict())


@app.route("/Info", methods=["POST"])
def add_Info():
    data = request.get_json(silent=True)
    error = validate_data(data, require_all=True)

    if error:
        return jsonify({"error": error}), 400

    new_info = Info(
        Name=data["Name"],
        Age=data["Age"],
        Occupation=data["Occupation"],
    )

    db.session.add(new_info)
    db.session.commit()

    return jsonify(new_info.to_dict()), 201


@app.route("/Info/<int:Info_id>", methods=["PUT"])
def update_Info(Info_id):
    info = db.session.get(Info, Info_id)

    if info is None:
        return jsonify({"error": "Info not found"}), 404

    data = request.get_json(silent=True)
    error = validate_data(data)

    if error:
        return jsonify({"error": error}), 400

    info.Name = data.get("Name", info.Name)
    info.Age = data.get("Age", info.Age)
    info.Occupation = data.get("Occupation", info.Occupation)

    db.session.commit()

    return jsonify(info.to_dict())


@app.route("/Info/<int:Info_id>", methods=["DELETE"])
def delete_Info(Info_id):
    info = db.session.get(Info, Info_id)

    if info is None:
        return jsonify({"error": "Info not found"}), 404

    db.session.delete(info)
    db.session.commit()

    return jsonify({"message": "Info was deleted"})


if __name__ == "__main__":
    app.run()