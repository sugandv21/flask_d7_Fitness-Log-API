from flask import Flask, request, redirect, url_for
from flask_restful import Api, Resource
from models import db, Workout

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///fitness.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
api = Api(app)

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return redirect(url_for("workouts"))

def validate_duration(duration):
    try:
        duration = int(duration)
        return duration > 0
    except (ValueError, TypeError):
        return False

class WorkoutListResource(Resource):
    def get(self):
        workouts = Workout.query.all()
        return {"status": "success", "workouts": [w.to_dict() for w in workouts]}, 200

    def post(self):
        data = request.get_json()
        if not data:
            return {"status": "error", "message": "Missing JSON body"}, 400

        user = data.get("user")
        type_ = data.get("type")
        duration = data.get("duration")

        if not user or not type_ or duration is None:
            return {"status": "error", "message": "User, Type, and Duration are required"}, 400

        if not validate_duration(duration):
            return {"status": "error", "message": "Duration must be a positive integer"}, 400

        new_workout = Workout(user=user, type=type_, duration=int(duration))
        db.session.add(new_workout)
        db.session.commit()

        return {"status": "success", "workout": new_workout.to_dict()}, 201


class WorkoutResource(Resource):
    def get(self, id):
        workout = Workout.query.get_or_404(id)
        return {"status": "success", "workout": workout.to_dict()}, 200

    def put(self, id):
        workout = Workout.query.get_or_404(id)
        data = request.get_json()

        if "user" in data:
            workout.user = data["user"]
        if "type" in data:
            workout.type = data["type"]
        if "duration" in data:
            if not validate_duration(data["duration"]):
                return {"status": "error", "message": "Duration must be a positive integer"}, 400
            workout.duration = int(data["duration"])

        db.session.commit()
        return {"status": "success", "workout": workout.to_dict()}, 200

    def delete(self, id):
        workout = Workout.query.get_or_404(id)
        db.session.delete(workout)
        db.session.commit()
        return {"status": "success", "message": "Workout deleted"}, 200


class WorkoutSummaryResource(Resource):
    def get(self):
        total_duration = db.session.query(db.func.sum(Workout.duration)).scalar() or 0
        return {"status": "success", "total_duration": total_duration}, 200

api.add_resource(WorkoutListResource, "/workouts", endpoint="workouts")
api.add_resource(WorkoutResource, "/workouts/<int:id>", endpoint="workout")
api.add_resource(WorkoutSummaryResource, "/summary", endpoint="summary")

if __name__ == "__main__":
    app.run(debug=False)

