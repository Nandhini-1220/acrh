from flask import Flask, render_template, request, redirect, url_for
import subprocess
import sys
import os

app = Flask(__name__)


@app.route("/")
def index():
	# List of exercises to render on the Home page
	exercises = [
		# Wrist Exercises
		{"key": "wrist_flexion", "name": "Wrist Flexion", "desc": "Bend wrist forward", "type": "wrist"},
		{"key": "radial_deviation", "name": "Radial Deviation", "desc": "Bend toward thumb", "type": "wrist"},
		{"key": "ulnar_deviation", "name": "Ulnar Deviation", "desc": "Bend toward pinky", "type": "wrist"},
		# Finger Exercises
		{"key": "finger_spread", "name": "Finger Spread", "desc": "Spread fingers apart", "type": "finger"},
		{"key": "thumb_opposition", "name": "Thumb Opposition", "desc": "Touch thumb to fingers", "type": "finger"},
		{"key": "finger_taps", "name": "Finger Taps", "desc": "Tap fingers on thumb", "type": "finger"},
		{"key": "finger_flexion", "name": "Finger Flexion", "desc": "Make fist and straighten", "type": "finger"},
		# Forearm Exercises
		{"key": "forearm_pronation", "name": "Forearm Pronation", "desc": "Rotate palm downward", "type": "forearm"},
		{"key": "forearm_supination", "name": "Forearm Supination", "desc": "Rotate palm upward", "type": "forearm"},
		{"key": "elbow_flexion", "name": "Elbow Flexion", "desc": "Bend elbow toward shoulder", "type": "forearm"},
		{"key": "elbow_extension", "name": "Elbow Extension", "desc": "Straighten arm fully", "type": "forearm"},
		# Shoulder Exercises
		{"key": "shoulder_flexion", "name": "Shoulder Flexion", "desc": "Raise arm forward", "type": "shoulder"},
		{"key": "shoulder_abduction", "name": "Shoulder Abduction", "desc": "Raise arm sideways", "type": "shoulder"},
		{"key": "shoulder_extension", "name": "Shoulder Extension", "desc": "Move arm backward", "type": "shoulder"},
		{"key": "shoulder_rotation", "name": "Shoulder Rotation", "desc": "Rotate shoulder inward/outward", "type": "shoulder"},
		# Functional Hand Activities
		{"key": "grasp_and_release", "name": "Grasp and Release", "desc": "Open and close fist", "type": "functional_hand"},
		{"key": "pinch_movement", "name": "Pinch Movement", "desc": "Thumb to index finger", "type": "functional_hand"},
		{"key": "finger_coordination", "name": "Finger Coordination", "desc": "Tap fingers on thumb", "type": "functional_hand"},
	]
	return render_template("index.html", exercises=exercises)


@app.route("/exercise/<exercise_key>")
def exercise_detail(exercise_key: str):
	# Map details similar to those used in the OpenCV app
	exercise_map = {
		"wrist_flexion": {
			"name": "Wrist Flexion",
			"instruction": "Bend your wrist forward as far as comfortable - aim for 60-90 deg.",
			"visual": "Imagine pushing your palm down toward your forearm",
			"target": (60, 80),
			"type": "wrist"
		},
		"radial_deviation": {
			"name": "Radial Deviation",
			"instruction": "Bend your wrist toward your thumb side - aim for 15-25 deg.",
			"visual": "Imagine pointing your thumb toward your forearm",
			"target": (15, 25),
			"type": "wrist"
		},
		"ulnar_deviation": {
			"name": "Ulnar Deviation",
			"instruction": "Bend your wrist toward your pinky side - aim for 25-35 deg.",
			"visual": "Imagine pointing your pinky toward your forearm",
			"target": (25, 35),
			"type": "wrist"
		},
		"finger_spread": {
			"name": "Finger Spread",
			"instruction": "Spread your fingers apart as wide as comfortable - aim for 80-120 px between fingers.",
			"visual": "Imagine spreading your fingers like a fan",
			"target": (80, 120),
			"type": "finger"
		},
		"thumb_opposition": {
			"name": "Thumb Opposition",
			"instruction": "Touch your thumb to each finger sequentially: index, middle, ring, pinky.",
			"visual": "Touch thumb to each finger like counting",
			"target": ["index", "middle", "ring", "pinky"],
			"type": "finger"
		},
		"finger_taps": {
			"name": "Finger Taps",
			"instruction": "Tap each finger on your thumb sequentially - keep steady rhythm.",
			"visual": "Tap each finger on your thumb like playing piano",
			"target": ["index", "middle", "ring", "pinky"],
			"type": "finger"
		},
		"finger_flexion": {
			"name": "Finger Flexion",
			"instruction": "Make a tight fist with all fingers, then fully straighten them - aim for 160-180 deg.",
			"visual": "Make a fist, then straighten fingers completely",
			"target": (160, 180),
			"type": "finger"
		},
		"forearm_pronation": {
			"name": "Forearm Pronation",
			"instruction": "Start with palm facing up, then rotate your forearm so the palm faces downward - aim for 80-100 deg.",
			"visual": "Imagine turning a doorknob clockwise",
			"target": (80, 100),
			"type": "forearm"
		},
		"forearm_supination": {
			"name": "Forearm Supination",
			"instruction": "Start with palm facing down, then rotate your forearm so the palm faces upward - aim for 80-100 deg.",
			"visual": "Imagine turning a doorknob counter-clockwise",
			"target": (80, 100),
			"type": "forearm"
		},
		"elbow_flexion": {
			"name": "Elbow Flexion",
			"instruction": "Start with arm straight, then bend your elbow to bring your hand toward your shoulder - aim for 40-70 deg.",
			"visual": "Imagine curling your arm like doing a bicep curl",
			"target": (40, 70),
			"type": "forearm"
		},
		"elbow_extension": {
			"name": "Elbow Extension",
			"instruction": "Start with elbow bent, then straighten your arm fully - aim for above 160 deg.",
			"visual": "Imagine pushing something away from you",
			"target": (160, 180),
			"type": "forearm"
		},
		"shoulder_flexion": {
			"name": "Shoulder Flexion",
			"instruction": "Raise your arm forward as far as comfortable - aim for 90-120 deg.",
			"visual": "Imagine reaching forward with your arm",
			"target": (90, 120),
			"type": "shoulder"
		},
		"shoulder_abduction": {
			"name": "Shoulder Abduction",
			"instruction": "Raise your arm sideways away from your body - aim for 90-120 deg.",
			"visual": "Imagine lifting your arm out to the side like making a T",
			"target": (90, 120),
			"type": "shoulder"
		},
		"shoulder_extension": {
			"name": "Shoulder Extension",
			"instruction": "Move your arm backward behind your body - aim for 30-60 deg.",
			"visual": "Imagine reaching backward with your arm",
			"target": (30, 60),
			"type": "shoulder"
		},
		"shoulder_rotation": {
			"name": "Shoulder Rotation",
			"instruction": "Rotate your shoulder inward and outward - aim for 45-90 deg.",
			"visual": "Imagine rotating your shoulder like stirring a pot",
			"target": (45, 90),
			"type": "shoulder"
		},
		"grasp_and_release": {
			"name": "Grasp and Release",
			"instruction": "Open and close your fist repeatedly - aim for full range of motion.",
			"visual": "Imagine grasping an object and then releasing it",
			"target": (0, 180),
			"type": "functional_hand"
		},
		"pinch_movement": {
			"name": "Pinch Movement",
			"instruction": "Touch your thumb to your index finger repeatedly - aim for precise contact.",
			"visual": "Imagine picking up a small object with your thumb and index finger",
			"target": ["index"],
			"type": "functional_hand"
		},
		"finger_coordination": {
			"name": "Finger Coordination",
			"instruction": "Tap each finger on your thumb sequentially - keep steady rhythm.",
			"visual": "Imagine playing notes on a small keyboard",
			"target": ["index", "middle", "ring", "pinky"],
			"type": "functional_hand"
		},
	}
	ex = exercise_map.get(exercise_key)
	if not ex:
		return redirect(url_for('index'))
	return render_template("exercise.html", ex_key=exercise_key, ex=ex)


@app.route("/run")
def run_camera():
	# Attempt to launch the OpenCV exercise app in a separate console window
	project_dir = os.path.dirname(os.path.abspath(__file__))

	# Support selecting an exercise via query param
	exercise_key = request.args.get("exercise")

	# Determine which script to run based on exercise type
	if exercise_key in ["finger_spread", "thumb_opposition", "finger_taps", "finger_flexion"]:
		script_path = os.path.join(project_dir, "finger.py")
		script_name = "finger.py"
	elif exercise_key in ["forearm_pronation", "forearm_supination", "elbow_flexion", "elbow_extension"]:
		script_path = os.path.join(project_dir, "forearm.py")
		script_name = "forearm.py"
	elif exercise_key in ["shoulder_flexion", "shoulder_abduction", "shoulder_extension", "shoulder_rotation"]:
		script_path = os.path.join(project_dir, "shoulder.py")
		script_name = "shoulder.py"
	elif exercise_key in ["grasp_and_release", "pinch_movement", "finger_coordination"]:
		script_path = os.path.join(project_dir, "functional_hand.py")
		script_name = "functional_hand.py"
	else:
		script_path = os.path.join(project_dir, "index.py")
		script_name = "index.py"

	if not os.path.isfile(script_path):
		return (f"{script_name} not found.", 404)

	try:
		# Always use the current Python interpreter (works with your venv)
		python_cmd = sys.executable
		env = os.environ.copy()
		if exercise_key:
			env["EXERCISE_KEY"] = exercise_key
		cmd = [python_cmd, script_path]
		creationflags = 0
		if os.name == "nt":
			creationflags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
		subprocess.Popen(cmd, cwd=project_dir, creationflags=creationflags, env=env)
		return (f"Launched {script_name}. If you don't see a new window, run it manually from a terminal: 'py {script_name}'", 200)
	except Exception as e:
		return (f"Failed to launch: {e}", 500)


@app.route("/feedback")
def feedback():
	# Simple feedback page shown after completing an exercise
	exercise_key = request.args.get("exercise")
	return render_template("feedback.html", exercise_key=exercise_key)


if __name__ == "__main__":
	# For local development
	app.run(host="0.0.0.0", port=5000, debug=True)


