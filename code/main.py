import io
import os
import random
import re
import webbrowser
from dotenv import load_dotenv
from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs
from groq import Groq
import pygame
import sounddevice as sd
import soundfile as sf

# 1. API Configuration
load_dotenv(override=True)
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
eleven_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

# 2. Audio Engine (Pygame Mixer)
SPEED_SAMPLE_RATE = 48000
pygame.mixer.init(frequency=SPEED_SAMPLE_RATE)

# 3. Comprehensive 3D WebGL Holographic Database (Full Body Coverage)
EXERCISE_3D_DATABASE = {
    # ---------------- CORE & ABDOMINALS ----------------
    "plank": {
        "title": "PRONE CORE ISOMETRIC PLANK",
        "category": "CORE / ABS",
        "target": "Rectus Abdominis, Transverse Abdominis & Anterior Core",
        "danger_zone": "Lumbar Hyperextension (Sagging Lower Back)",
        "telemetry_primary": "180° NEUTRAL SPINE",
        "telemetry_secondary": "POSTERIOR PELVIC TILT",
        "anim_type": "bench_press",
        "cues": [
            "Elbows stacked directly underneath shoulders; press forearms firmly into floor.",
            "Posteriorly tilt pelvis and lock glutes tight to eliminate lower back arching.",
            "Brace abdominal wall continuously as if anticipating a direct impact."
        ],
        "pain_radar": "Lower back aching indicates loss of abdominal bracing and lumbar spine sagging."
    },
    "deadbug": {
        "title": "SUPINE CONTRA-LATERAL DEADBUG",
        "category": "CORE / ABS",
        "target": "Deep Transverse Abdominis & Rotational Stabilizers",
        "danger_zone": "Rib Flare & Spinal Shear",
        "telemetry_primary": "0° LUMBAR GAP",
        "telemetry_secondary": "RECIPROCAL ARM/LEG DRIVE",
        "anim_type": "bench_press",
        "cues": [
            "Glue lumbar spine flat to floor; eliminate any space under lower back.",
            "Extend opposite arm and heel slowly while maintaining abdominal intra-abdominal pressure.",
            "Exhale hard on limb extension; pause for 1 second before alternating."
        ],
        "pain_radar": "Pinching in front hip flexor indicates loss of deep abdominal activation."
    },

    # ---------------- 8 DEDICATED SHOULDER EXERCISES ----------------
    "overhead press": {
        "title": "OVERHEAD BARBELL MILITARY PRESS",
        "category": "SHOULDERS",
        "target": "Anterior Deltoid, Upper Trapezius & Triceps",
        "danger_zone": "Subacromial Impingement & Lumbar Hyperextension",
        "telemetry_primary": "30° SCAPULAR PLANE",
        "telemetry_secondary": "HAND GRIP: 100% LOCKED",
        "anim_type": "overhead_press",
        "cues": [
            "Wrap thumbs fully around the Olympic bar; squeeze knurling to trigger rotator cuff activation.",
            "Press barbell vertically along scapular plane (30° forward of coronal axis).",
            "Shrug upper traps at terminal lockout to clear subacromial space."
        ],
        "pain_radar": "Pinching atop shoulder indicates pressing behind neck plane. Lumbar aching indicates spine arching."
    },
    "lateral raise": {
        "title": "DUMBBELL LATERAL RAISE",
        "category": "SHOULDERS",
        "target": "Lateral Head Deltoid Cap (Shoulder Width)",
        "danger_zone": "Supraspinatus Tendon Pinching",
        "telemetry_primary": "85° SCAPTION ARC",
        "telemetry_secondary": "THUMB LEVEL ROTATION",
        "anim_type": "lateral_raise",
        "cues": [
            "Fingers wrapped firmly around dumbbell center; lead movement with elbows.",
            "Elevate arms in scaption plane (20–30° forward of chest plane).",
            "Halt at parallel; never internally rotate shoulders (thumbs down)."
        ],
        "pain_radar": "Upper trap/neck cramping indicates shrugging the load. Clicking indicates internal glenohumeral rotation."
    },
    "arnold press": {
        "title": "SEATED DUMBBELL ARNOLD PRESS",
        "category": "SHOULDERS",
        "target": "Anterior Deltoids, Lateral Head & Rotator Cuff",
        "danger_zone": "Premature Glenohumeral Rotation",
        "telemetry_primary": "180° TRANSVERSE ROTATION",
        "telemetry_secondary": "WRIST AXIS LOCKED",
        "anim_type": "arnold_press",
        "cues": [
            "Start palms facing chest at clavicle level in full supination.",
            "Rotate wrists smoothly outward only as dumbbells clear eye level.",
            "Avoid flaring elbows wide before upward drive begins."
        ],
        "pain_radar": "Anterior capsule pain occurs if weights flare outward before clearing chest line."
    },
    "rear delt fly": {
        "title": "BENT-OVER REAR DELT FLY",
        "category": "SHOULDERS",
        "target": "Posterior Deltoid, Infraspinatus & Rhomboids",
        "danger_zone": "Cervical Neck Strain & Torso Momentum",
        "telemetry_primary": "45° HIP HINGE",
        "telemetry_secondary": "HORIZ. ABDUCTION",
        "anim_type": "lateral_raise",
        "cues": [
            "Hinge hips back into flat 45° torso posture with neutral cervical spine.",
            "Grip dumbbells firmly with pinkies leading; do not pinch shoulder blades excessively.",
            "Hold contraction at top for 1 full second without swinging hips."
        ],
        "pain_radar": "Lower back pain indicates loss of hamstring tension and rounding lumbar spine."
    },
    "face pull": {
        "title": "CABLE ROPE FACE PULL",
        "category": "SHOULDERS",
        "target": "Posterior Deltoids, Infraspinatus & Middle Traps",
        "danger_zone": "Internal Rotation Leaks & Lumbar Sway",
        "telemetry_primary": "EXTERNAL ROTATION 90°",
        "telemetry_secondary": "EYE-LEVEL VECTOR",
        "anim_type": "lateral_raise",
        "cues": [
            "Grip rope attachment with thumbs pointed toward you.",
            "Drive elbows back while externally rotating hands back past ears.",
            "Keep ribcage pulled down; do not lean backward to heave weight."
        ],
        "pain_radar": "Front shoulder pinch indicates elbows are pulling higher than hands."
    },
    "front raise": {
        "title": "DUMBBELL FRONT RAISE",
        "category": "SHOULDERS",
        "target": "Anterior Deltoid & Clavicular Pectoralis",
        "danger_zone": "Spinal Extension Momentum",
        "telemetry_primary": "90° SAGITTAL ELEVATION",
        "telemetry_secondary": "0° TORSO SWAY",
        "anim_type": "overhead_press",
        "cues": [
            "Maintain strict standing posture without leaning back as weights rise.",
            "Raise dumbbells to chin height with knuckles facing forward.",
            "Control eccentric negative for 3 full seconds down to thighs."
        ],
        "pain_radar": "Lower back pinching indicates rocking hips forward to create momentum."
    },
    "upright row": {
        "title": "DUMBBELL UPRIGHT ROW",
        "category": "SHOULDERS",
        "target": "Lateral Deltoids & Upper Trapezius",
        "danger_zone": "Subacromial Impingement (Elbows Above Wrists)",
        "telemetry_primary": "MAX 80° ABDUCTION",
        "telemetry_secondary": "WIDE GRIP ANGLE",
        "anim_type": "overhead_press",
        "cues": [
            "Use dumbbells rather than a straight bar to allow natural wrist rotation.",
            "Pull up until elbows reach chest height; never pull higher than shoulders.",
            "Keep weights close to body along vertical center of mass."
        ],
        "pain_radar": "Sharp front-shoulder pain occurs if elbows pull higher than parallel."
    },
    "rotator cuff raise": {
        "title": "PRONE Y-T-W ROTATOR SCAPULAR RAISES",
        "category": "SHOULDERS",
        "target": "Supraspinatus, Infraspinatus, Teres Minor & Lower Trapezius",
        "danger_zone": "Over-Activating Upper Traps",
        "telemetry_primary": "THUMBS-UP VECTOR",
        "telemetry_secondary": "SCAPULAR RETRACTION",
        "anim_type": "lateral_raise",
        "cues": [
            "Hold light micro-dumbbells with thumbs pointed upward toward ceiling.",
            "Lead every movement through mid-back and rear shoulder blades.",
            "Do not shrug upper traps up toward ears."
        ],
        "pain_radar": "Neck tightening indicates shrugging upper traps instead of engaging lower scapular stabilizers."
    },

    # ---------------- CHEST & PUSH ----------------
    "bench press": {
        "title": "FLAT BARBELL BENCH PRESS",
        "category": "CHEST",
        "target": "Sternal Pectoralis Major, Anterior Deltoids & Triceps",
        "danger_zone": "Anterior Shoulder Impingement",
        "telemetry_primary": "48° SCAPULAR TUCK",
        "telemetry_secondary": "GRIP: FULL KNURL WRAP",
        "anim_type": "bench_press",
        "cues": [
            "Clamp thumbs around bar directly above wrists; lock wrists straight.",
            "Retract and pin shoulder blades firmly into bench pad.",
            "Tuck elbows 45° to 60° relative to ribcage; do not flare perpendicular."
        ],
        "pain_radar": "Front shoulder pinch indicates flared elbows impinging rotator cuff."
    },

    # ---------------- LEGS & LOWER BODY ----------------
    "squat": {
        "title": "BARBELL SQUAT // LOWER CHAIN",
        "category": "LEGS",
        "target": "Quadriceps Femoris, Gluteus Maximus & Core",
        "danger_zone": "Patellar Valgus Collapse & Lumbar Flexion",
        "telemetry_primary": "100° DEPTH ANGLE",
        "telemetry_secondary": "BAR ON TRAPS // FINGERS OVER",
        "anim_type": "squat",
        "cues": [
            "Rest barbell across upper traps; hands firmly gripping bar to pin it to upper back.",
            "Hinge hips back before breaking knees forward.",
            "Keep knees tracking outward over middle toes; descend to parallel."
        ],
        "pain_radar": "Front patella pain indicates forward knee shift without hip loading."
    },

    # ---------------- BACK & POSTERIOR CHAIN ----------------
    "deadlift": {
        "title": "CONVENTIONAL POSTERIOR DEADLIFT",
        "category": "BACK / POSTERIOR",
        "target": "Hamstrings, Gluteus Maximus, Lats & Erector Spinae",
        "danger_zone": "Lumbar Flexion Under Tensile Load",
        "telemetry_primary": "180° NEUTRAL SPINE",
        "telemetry_secondary": "HOOK/OVERHAND GRIP",
        "anim_type": "deadlift",
        "cues": [
            "Fingers locked tightly around barbell outside knees; bar touching shins.",
            "Push floor away with legs; lock hips and knees simultaneously.",
            "Do not hyperextend lower back at terminal lockout."
        ],
        "pain_radar": "Lumbar rounding creates acute spinal shear. Keep abdominal wall braced."
    }
}


def find_strictly_relevant_exercises(prompt_text: str, reply_text: str = "") -> list:
    """Accurately maps requested muscle groups to matching 3D models with strict priority."""
    user_p = prompt_text.lower()

    if any(w in user_p for w in ["ab", "abs", "core", "plank", "belly", "stomach", "six pack", "6 pack"]):
        return ["plank", "deadbug"]
    if any(w in user_p for w in ["shoulder", "shoulders", "delt", "delts", "overhead"]):
        return [
            "overhead press", "lateral raise", "arnold press", "rear delt fly",
            "face pull", "front raise", "upright row", "rotator cuff raise"
        ]
    if any(w in user_p for w in ["chest", "bench", "pec", "pecs", "push up", "pushup"]):
        return ["bench press"]
    if any(w in user_p for w in ["leg", "legs", "quad", "quads", "squat", "calves", "glute", "glutes", "hamstring"]):
        return ["squat"]
    if any(w in user_p for w in ["back", "lat", "lats", "deadlift", "pull up", "pullup", "row"]):
        return ["deadlift"]
    if any(w in user_p for w in ["arm", "arms", "bicep", "biceps", "tricep", "triceps"]):
        return ["overhead press", "bench press"]

    full_context = reply_text.lower()
    if any(w in full_context for w in ["plank", "deadbug", "core", "abs", "abdominals"]):
        return ["plank", "deadbug"]
    if any(w in full_context for w in ["shoulder", "delt", "overhead press", "lateral raise"]):
        return [
            "overhead press", "lateral raise", "arnold press", "rear delt fly",
            "face pull", "front raise", "upright row", "rotator cuff raise"
        ]
    if any(w in full_context for w in ["bench", "chest", "pec"]):
        return ["bench press"]
    if any(w in full_context for w in ["squat", "quad", "leg"]):
        return ["squat"]
    if any(w in full_context for w in ["deadlift", "lat", "back"]):
        return ["deadlift"]

    return ["overhead press", "lateral raise", "bench press", "squat"]


def generate_and_open_3d_webgl_viewer(exercise_keys: list):
    """Generates an interactive WebGL Three.js 3D Holo-Mannequin Dashboard (Mode 2 Only)."""
    cards_html = ""

    for idx, ex in enumerate(exercise_keys):
        data = EXERCISE_3D_DATABASE.get(ex, EXERCISE_3D_DATABASE["plank"])
        cues_html = "".join([f"<li>{c}</li>" for c in data['cues']])
        canvas_id = f"glCanvas_{idx}"

        cards_html += f"""
        <div class="hud-card">
            <div class="hud-header">
                <div>
                    <h2>{data['title']}</h2>
                    <div class="hud-target">TARGET MATRIX: {data['target']}</div>
                </div>
                <span class="hud-badge">{data['category']}</span>
            </div>

            <div class="hud-telemetry-bar">
                <div class="hud-stat">
                    <span class="hud-label">VECTOR TELEMETRY</span>
                    <span class="hud-val">{data['telemetry_primary']}</span>
                </div>
                <div class="hud-stat">
                    <span class="hud-label">CALIBRATION</span>
                    <span class="hud-val">{data['telemetry_secondary']}</span>
                </div>
            </div>

            <div class="hud-stage-3d">
                <div class="canvas-wrapper">
                    <canvas id="{canvas_id}" data-anim="{data['anim_type']}"></canvas>
                </div>
                <div class="hud-ctrl-hint">🖱️ DRAG: Orbit 360° Camera | SCROLL: Zoom In on Form</div>
            </div>

            <div class="hud-danger-box">
                <div class="hud-danger-title">⚠️ BIOMECHANICAL DANGER RADAR:</div>
                <p class="hud-danger-text">{data['danger_zone']}</p>
                <p class="hud-danger-desc">{data['pain_radar']}</p>
            </div>

            <div class="hud-checkpoint-header">FORM MASTERY SPECIFICATIONS:</div>
            <ul class="hud-cues-list">{cues_html}</ul>
        </div>
        """

    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Gym Buddy AI - 3D Realistic Articulated Biomechanical Suite</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Rajdhani:wght@500;600;700&display=swap');

        body {{
            background: #030712;
            color: #e0f2fe;
            font-family: 'Rajdhani', sans-serif;
            margin: 0;
            padding: 24px;
            background-image: 
                radial-gradient(circle at 50% 0%, rgba(14, 165, 233, 0.15) 0%, transparent 60%),
                linear-gradient(rgba(14, 165, 233, 0.04) 1px, transparent 1px),
                linear-gradient(90deg, rgba(14, 165, 233, 0.04) 1px, transparent 1px);
            background-size: 100% 100%, 30px 30px, 30px 30px;
        }}
        .top-banner {{ text-align: center; margin-bottom: 24px; }}
        .top-banner h1 {{
            margin: 0;
            font-family: 'Orbitron', monospace;
            font-size: 28px;
            font-weight: 900;
            color: #38bdf8;
            letter-spacing: 2px;
            text-shadow: 0 0 20px rgba(56, 189, 248, 0.6);
        }}
        .top-banner p {{
            color: #94a3b8;
            font-size: 14px;
            margin-top: 6px;
            font-family: monospace;
            letter-spacing: 1px;
        }}
        .grid-container {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(430px, 1fr));
            gap: 24px;
            max-width: 1800px;
            margin: 0 auto;
        }}
        .hud-card {{
            background: rgba(15, 23, 42, 0.88);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 14px;
            padding: 22px;
            box-shadow: 0 0 30px rgba(2, 132, 199, 0.2);
            display: flex;
            flex-direction: column;
        }}
        .hud-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            border-bottom: 1px solid rgba(56, 189, 248, 0.25);
            padding-bottom: 10px;
            margin-bottom: 10px;
        }}
        h2 {{
            margin: 0;
            font-family: 'Orbitron', monospace;
            font-size: 16px;
            color: #f0f9ff;
            letter-spacing: 1px;
        }}
        .hud-target {{ color: #38bdf8; font-size: 12px; margin-top: 4px; font-family: monospace; }}
        .hud-badge {{
            background: rgba(14, 165, 233, 0.2);
            color: #38bdf8;
            border: 1px solid #0284c7;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 11px;
            font-family: 'Orbitron', monospace;
            font-weight: 700;
        }}
        .hud-telemetry-bar {{
            display: flex;
            justify-content: space-between;
            background: rgba(2, 6, 23, 0.9);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 6px;
            padding: 8px 14px;
            margin-bottom: 12px;
        }}
        .hud-stat {{ display: flex; flex-direction: column; }}
        .hud-label {{ font-size: 9px; color: #64748b; font-family: monospace; }}
        .hud-val {{ font-size: 13px; color: #38bdf8; font-family: 'Orbitron', monospace; font-weight: 700; }}

        .hud-stage-3d {{
            position: relative;
            background: #010409;
            border-radius: 8px;
            border: 1px solid rgba(56, 189, 248, 0.3);
            margin-bottom: 14px;
            overflow: hidden;
        }}
        .canvas-wrapper {{
            width: 100%;
            height: 300px;
            cursor: grab;
        }}
        .canvas-wrapper:active {{ cursor: grabbing; }}
        .hud-ctrl-hint {{
            position: absolute;
            bottom: 6px;
            left: 0;
            right: 0;
            text-align: center;
            font-family: monospace;
            font-size: 10px;
            color: #64748b;
            background: rgba(3, 7, 18, 0.7);
            padding: 3px 0;
            pointer-events: none;
        }}

        .hud-danger-box {{
            background: rgba(239, 68, 68, 0.08);
            border: 1px solid rgba(239, 68, 68, 0.35);
            border-radius: 8px;
            padding: 12px 14px;
            margin-bottom: 12px;
        }}
        .hud-danger-title {{
            color: #f87171;
            font-family: 'Orbitron', monospace;
            font-size: 11px;
            font-weight: 700;
            margin-bottom: 4px;
        }}
        .hud-danger-text {{ color: #fecaca; font-size: 12px; margin: 0 0 4px 0; font-weight: 600; }}
        .hud-danger-desc {{ color: #94a3b8; font-size: 11px; margin: 0; line-height: 1.4; }}

        .hud-checkpoint-header {{
            font-family: 'Orbitron', monospace;
            font-size: 11px;
            color: #f8fafc;
            margin-bottom: 6px;
        }}
        .hud-cues-list {{
            padding-left: 18px;
            font-size: 13px;
            line-height: 1.5;
            color: #cbd5e1;
            margin: 0;
        }}
    </style>
</head>
<body>
    <div class="top-banner">
        <h1>GYM BUDDY AI // 3D BIOMECHANICAL MOTION SUITE</h1>
        <p>REALISTIC ANATOMICAL PHYSIQUE • TRUE ARTICULATED BARBELL GRIP • 360° ORBIT TELEMETRY</p>
    </div>
    <div class="grid-container">
        {cards_html}
    </div>

    <script>
        function solveIK(shoulder, targetHand, L1, L2, poleVec) {{
            const dVec = new THREE.Vector3().subVectors(targetHand, shoulder);
            let dist = dVec.length();
            dist = Math.max(0.04, Math.min(dist, L1 + L2 - 0.002));

            const cosA = (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist);
            const alpha = Math.acos(Math.max(-1, Math.min(1, cosA)));

            const dir = dVec.clone().normalize();
            const poleProj = poleVec.clone().sub(dir.clone().multiplyScalar(poleVec.dot(dir)));
            const normal = (poleProj.length() > 0.001) ? poleProj.normalize() : new THREE.Vector3(0, 0, 1);

            const elbow = shoulder.clone()
                .add(dir.clone().multiplyScalar(L1 * Math.cos(alpha)))
                .add(normal.clone().multiplyScalar(L1 * Math.sin(alpha)));

            return {{ elbow: elbow, hand: targetHand }};
        }}

        function connectJoints(mesh, p1, p2) {{
            const mid = new THREE.Vector3().addVectors(p1, p2).multiplyScalar(0.5);
            mesh.position.copy(mid);
            const dir = new THREE.Vector3().subVectors(p2, p1);
            const len = dir.length();
            mesh.scale.set(1, len, 1);
            mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
        }}

        function createHandWithGrip(skinMat, jointMat, isLeft) {{
            const hand = new THREE.Group();
            const palm = new THREE.Mesh(new THREE.BoxGeometry(0.065, 0.05, 0.04), skinMat);
            hand.add(palm);

            const fingerGeo = new THREE.TorusGeometry(0.024, 0.007, 8, 16, Math.PI * 1.25);
            for (let i = 0; i < 4; i++) {{
                const f = new THREE.Mesh(fingerGeo, skinMat);
                f.position.x = (i - 1.5) * 0.015;
                f.position.y = 0.01;
                f.rotation.y = Math.PI / 2;
                f.rotation.z = Math.PI * 0.15;
                hand.add(f);
            }}

            const thumb = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.038, 8), skinMat);
            thumb.position.set(isLeft ? 0.035 : -0.035, -0.015, -0.012);
            thumb.rotation.z = isLeft ? 0.8 : -0.8;
            hand.add(thumb);

            const wristNode = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 10), jointMat);
            wristNode.position.y = -0.025;
            hand.add(wristNode);

            return hand;
        }}

        document.querySelectorAll('canvas').forEach((canvas) => {{
            const animType = canvas.getAttribute('data-anim');
            const width = canvas.parentElement.clientWidth;
            const height = 300;

            const scene = new THREE.Scene();
            const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 100);
            camera.position.set(0, 1.45, 3.6);

            const renderer = new THREE.WebGLRenderer({{ canvas: canvas, antialias: true, alpha: true }});
            renderer.setSize(width, height);
            renderer.setPixelRatio(window.devicePixelRatio);

            const controls = new THREE.OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;
            controls.maxDistance = 5.5;
            controls.minDistance = 1.8;

            const grid = new THREE.GridHelper(10, 24, 0x0284c7, 0x1e293b);
            grid.position.y = -0.85;
            scene.add(grid);

            scene.add(new THREE.AmbientLight(0x38bdf8, 0.8));
            const keyLight = new THREE.DirectionalLight(0xffffff, 1.1);
            keyLight.position.set(3, 5, 4);
            scene.add(keyLight);
            const rimLight = new THREE.DirectionalLight(0x0284c7, 0.9);
            rimLight.position.set(-3, 3, -2);
            scene.add(rimLight);

            const armorMat = new THREE.MeshStandardMaterial({{ color: 0x0f172a, roughness: 0.35, metalness: 0.85 }});
            const skinMat = new THREE.MeshStandardMaterial({{ color: 0x0284c7, roughness: 0.3, metalness: 0.55 }});
            const musclePumpMat = new THREE.MeshStandardMaterial({{ color: 0xf97316, emissive: 0xf97316, emissiveIntensity: 0.55, roughness: 0.25 }});
            const chromeMat = new THREE.MeshStandardMaterial({{ color: 0xf8fafc, roughness: 0.15, metalness: 0.95 }});
            const plateRedMat = new THREE.MeshStandardMaterial({{ color: 0xef4444, roughness: 0.3, metalness: 0.5 }});
            const plateBlueMat = new THREE.MeshStandardMaterial({{ color: 0x2563eb, roughness: 0.3, metalness: 0.5 }});
            const jointMat = new THREE.MeshBasicMaterial({{ color: 0x10b981 }});

            const body = new THREE.Group();

            const head = new THREE.Mesh(new THREE.SphereGeometry(0.16, 16, 16), armorMat);
            head.position.y = 1.48;
            const visor = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.06, 0.12), musclePumpMat);
            visor.position.set(0, 1.48, 0.11);
            body.add(head);
            body.add(visor);

            const traps = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.28, 0.14, 12), armorMat);
            traps.position.y = 1.34;
            body.add(traps);

            const pecL = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.22, 0.16), musclePumpMat);
            pecL.position.set(-0.11, 1.18, 0.06);
            body.add(pecL);
            const pecR = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.22, 0.16), musclePumpMat);
            pecR.position.set(0.11, 1.18, 0.06);
            body.add(pecR);

            const lats = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.22, 0.38, 12), armorMat);
            lats.position.y = 1.12;
            body.add(lats);

            for (let r = 0; r < 3; r++) {{
                const ab1 = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.07, 0.06), musclePumpMat);
                ab1.position.set(-0.05, 0.90 - r * 0.085, 0.13);
                const ab2 = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.07, 0.06), musclePumpMat);
                ab2.position.set(0.05, 0.90 - r * 0.085, 0.13);
                body.add(ab1);
                body.add(ab2);
            }}

            const pelvis = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.20, 0.22, 12), armorMat);
            pelvis.position.y = 0.58;
            body.add(pelvis);

            const shoulderL = new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 14), musclePumpMat);
            shoulderL.position.set(-0.38, 1.28, 0);
            body.add(shoulderL);
            const shoulderR = new THREE.Mesh(new THREE.SphereGeometry(0.11, 14, 14), musclePumpMat);
            shoulderR.position.set(0.38, 1.28, 0);
            body.add(shoulderR);

            const legL = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.08, 0.82, 12), armorMat);
            legL.position.set(-0.16, 0.08, 0);
            body.add(legL);
            const legR = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.08, 0.82, 12), armorMat);
            legR.position.set(0.16, 0.08, 0);
            body.add(legR);

            const footL = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.07, 0.22), skinMat);
            footL.position.set(-0.16, -0.38, 0.06);
            body.add(footL);
            const footR = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.07, 0.22), skinMat);
            footR.position.set(0.16, -0.38, 0.06);
            body.add(footR);

            scene.add(body);

            const L1 = 0.36;
            const L2 = 0.34;

            const upperArmL = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.058, 1, 12), skinMat);
            const forearmL = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.046, 1, 12), skinMat);
            const elbowNodeL = new THREE.Mesh(new THREE.SphereGeometry(0.042, 10, 10), jointMat);
            scene.add(upperArmL);
            scene.add(forearmL);
            scene.add(elbowNodeL);

            const upperArmR = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.058, 1, 12), skinMat);
            const forearmR = new THREE.Mesh(new THREE.CylinderGeometry(0.058, 0.046, 1, 12), skinMat);
            const elbowNodeR = new THREE.Mesh(new THREE.SphereGeometry(0.042, 10, 10), jointMat);
            scene.add(upperArmR);
            scene.add(forearmR);
            scene.add(elbowNodeR);

            const handL = createHandWithGrip(skinMat, jointMat, true);
            const handR = createHandWithGrip(skinMat, jointMat, false);
            scene.add(handL);
            scene.add(handR);

            const barbell = new THREE.Group();
            const barShaft = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 2.1, 16), chromeMat);
            barShaft.rotation.z = Math.PI / 2;
            barbell.add(barShaft);

            const collarL = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.08, 12), chromeMat);
            collarL.rotation.z = Math.PI / 2;
            collarL.position.x = -0.72;
            barbell.add(collarL);

            const plate1L = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.06, 20), plateRedMat);
            plate1L.rotation.z = Math.PI / 2;
            plate1L.position.x = -0.80;
            barbell.add(plate1L);

            const plate2L = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.04, 20), plateBlueMat);
            plate2L.rotation.z = Math.PI / 2;
            plate2L.position.x = -0.88;
            barbell.add(plate2L);

            const collarR = collarL.clone();
            collarR.position.x = 0.72;
            barbell.add(collarR);

            const plate1R = plate1L.clone();
            plate1R.position.x = 0.80;
            barbell.add(plate1R);

            const plate2R = plate2L.clone();
            plate2R.position.x = 0.88;
            barbell.add(plate2R);

            const dbL = new THREE.Group();
            const dbShaftL = new THREE.Mesh(new THREE.CylinderGeometry(0.014, 0.014, 0.18, 12), chromeMat);
            dbShaftL.rotation.z = Math.PI / 2;
            dbL.add(dbShaftL);
            const dbHead1L = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.06, 16), plateRedMat);
            dbHead1L.rotation.z = Math.PI / 2;
            dbHead1L.position.x = -0.09;
            dbL.add(dbHead1L);
            const dbHead2L = dbHead1L.clone();
            dbHead2L.position.x = 0.09;
            dbL.add(dbHead2L);

            const dbR = dbL.clone();

            const isDumbbell = (animType === "lateral_raise" || animType === "arnold_press");
            if (isDumbbell) {{
                scene.add(dbL);
                scene.add(dbR);
            }} else {{
                scene.add(barbell);
            }}

            if (animType === "bench_press") {{
                const bench = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.14, 1.4), armorMat);
                bench.position.set(0, 0.38, 0);
                scene.add(bench);
                body.rotation.x = -Math.PI / 2;
                body.position.set(0, 0.52, 0.1);
            }}

            const clock = new THREE.Clock();

            function animate() {{
                requestAnimationFrame(animate);
                const t = clock.getElapsedTime();
                const cycle = Math.sin(t * 2.2);

                const shoulderPosL = new THREE.Vector3(-0.38, 1.28, 0);
                const shoulderPosR = new THREE.Vector3(0.38, 1.28, 0);

                if (animType === "overhead_press") {{
                    const barY = 1.28 + (cycle + 1) * 0.32;
                    const barZ = 0.12 - (cycle + 1) * 0.04;
                    barbell.position.set(0, barY, barZ);

                    const handTargetL = new THREE.Vector3(-0.46, barY, barZ);
                    const handTargetR = new THREE.Vector3(0.46, barY, barZ);

                    const ikL = solveIK(shoulderPosL, handTargetL, L1, L2, new THREE.Vector3(-0.35, -0.6, 0.8));
                    const ikR = solveIK(shoulderPosR, handTargetR, L1, L2, new THREE.Vector3(0.35, -0.6, 0.8));

                    connectJoints(upperArmL, shoulderPosL, ikL.elbow);
                    connectJoints(forearmL, ikL.elbow, ikL.hand);
                    elbowNodeL.position.copy(ikL.elbow);
                    handL.position.copy(ikL.hand);
                    handL.rotation.set(0, 0, 0);

                    connectJoints(upperArmR, shoulderPosR, ikR.elbow);
                    connectJoints(forearmR, ikR.elbow, ikR.hand);
                    elbowNodeR.position.copy(ikR.elbow);
                    handR.position.copy(ikR.hand);
                    handR.rotation.set(0, 0, 0);

                }} else if (animType === "bench_press") {{
                    const barY = 0.72 + (cycle + 1) * 0.28;
                    const barZ = 0.15;
                    barbell.position.set(0, barY, barZ);

                    const sL = new THREE.Vector3(-0.34, 0.52, 0.1);
                    const sR = new THREE.Vector3(0.34, 0.52, 0.1);

                    const handTargetL = new THREE.Vector3(-0.46, barY, barZ);
                    const handTargetR = new THREE.Vector3(0.46, barY, barZ);

                    const ikL = solveIK(sL, handTargetL, L1, L2, new THREE.Vector3(-0.5, -0.4, -0.7));
                    const ikR = solveIK(sR, handTargetR, L1, L2, new THREE.Vector3(0.5, -0.4, -0.7));

                    connectJoints(upperArmL, sL, ikL.elbow);
                    connectJoints(forearmL, ikL.elbow, ikL.hand);
                    elbowNodeL.position.copy(ikL.elbow);
                    handL.position.copy(ikL.hand);

                    connectJoints(upperArmR, sR, ikR.elbow);
                    connectJoints(forearmR, ikR.elbow, ikR.hand);
                    elbowNodeR.position.copy(ikR.elbow);
                    handR.position.copy(ikR.hand);

                }} else if (animType === "squat") {{
                    const drop = (cycle + 1) * 0.22;
                    body.position.y = -drop;
                    barbell.position.set(0, 1.34 - drop, -0.06);

                    const curShoulderL = new THREE.Vector3(-0.38, 1.28 - drop, 0);
                    const curShoulderR = new THREE.Vector3(0.38, 1.28 - drop, 0);

                    const handTargetL = new THREE.Vector3(-0.50, 1.34 - drop, -0.06);
                    const handTargetR = new THREE.Vector3(0.50, 1.34 - drop, -0.06);

                    const ikL = solveIK(curShoulderL, handTargetL, L1, L2, new THREE.Vector3(-0.4, -0.8, -0.4));
                    const ikR = solveIK(curShoulderR, handTargetR, L1, L2, new THREE.Vector3(0.4, -0.8, -0.4));

                    connectJoints(upperArmL, curShoulderL, ikL.elbow);
                    connectJoints(forearmL, ikL.elbow, ikL.hand);
                    elbowNodeL.position.copy(ikL.elbow);
                    handL.position.copy(ikL.hand);

                    connectJoints(upperArmR, curShoulderR, ikR.elbow);
                    connectJoints(forearmR, ikR.elbow, ikR.hand);
                    elbowNodeR.position.copy(ikR.elbow);
                    handR.position.copy(ikR.hand);

                }} else if (animType === "deadlift") {{
                    const lift = (cycle + 1) * 0.28;
                    barbell.position.set(0, 0.22 + lift, 0.22);
                    body.position.y = -0.28 + lift * 0.8;

                    const curShoulderL = new THREE.Vector3(-0.38, 1.28 + body.position.y, 0.05);
                    const curShoulderR = new THREE.Vector3(0.38, 1.28 + body.position.y, 0.05);

                    const handTargetL = new THREE.Vector3(-0.32, barbell.position.y, 0.22);
                    const handTargetR = new THREE.Vector3(0.32, barbell.position.y, 0.22);

                    const ikL = solveIK(curShoulderL, handTargetL, L1, L2, new THREE.Vector3(-0.1, -0.2, -0.4));
                    const ikR = solveIK(curShoulderR, handTargetR, L1, L2, new THREE.Vector3(0.1, -0.2, -0.4));

                    connectJoints(upperArmL, curShoulderL, ikL.elbow);
                    connectJoints(forearmL, ikL.elbow, ikL.hand);
                    elbowNodeL.position.copy(ikL.elbow);
                    handL.position.copy(ikL.hand);

                    connectJoints(upperArmR, curShoulderR, ikR.elbow);
                    connectJoints(forearmR, ikR.elbow, ikR.hand);
                    elbowNodeR.position.copy(ikR.elbow);
                    handR.position.copy(ikR.hand);

                }} else if (isDumbbell) {{
                    const arc = (cycle + 1) * 0.45;
                    const handTargetL = new THREE.Vector3(-0.40 - arc * 0.55, 0.65 + arc * 0.65, arc * 0.25);
                    const handTargetR = new THREE.Vector3(0.40 + arc * 0.55, 0.65 + arc * 0.65, arc * 0.25);

                    const ikL = solveIK(shoulderPosL, handTargetL, L1, L2, new THREE.Vector3(-0.8, 0.2, 0.2));
                    const ikR = solveIK(shoulderPosR, handTargetR, L1, L2, new THREE.Vector3(0.8, 0.2, 0.2));

                    connectJoints(upperArmL, shoulderPosL, ikL.elbow);
                    connectJoints(forearmL, ikL.elbow, ikL.hand);
                    elbowNodeL.position.copy(ikL.elbow);
                    handL.position.copy(ikL.hand);
                    dbL.position.copy(ikL.hand);

                    connectJoints(upperArmR, shoulderPosR, ikR.elbow);
                    connectJoints(forearmR, ikR.elbow, ikR.hand);
                    elbowNodeR.position.copy(ikR.elbow);
                    handR.position.copy(ikR.hand);
                    dbR.position.copy(ikR.hand);
                }}

                controls.update();
                renderer.render(scene, camera);
            }}
            animate();
        }});
    </script>
</body>
</html>
"""
    local_path = os.path.abspath("active_form_check.html")
    with open(local_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    webbrowser.open_new_tab(f"file:///{local_path.replace(os.sep, '/')}")


# 4. Parody Fitness Coach Profiles (Original Distinct Identities)
COACH_PROFILES = {
    "1": {
        "name": "The Boulder",
        "voice_id": "K0uLDt6Ij8PQluqH29q6",
        "voice_settings": VoiceSettings(stability=0.50, similarity_boost=0.75, style=0.0, use_speaker_boost=True),
        "welcomes_mode1": ["The Quarry is open! You brought the motivation, I'll bring the mountain of muscle. Step right up and give Coach Boulder the prompt!"],
        "welcome_mode2": "What's good! The Quarry is officially open. Whether we're talking heavy chains, form checks, mind-muscle connection, meal preps, or 3D holo-matrix diagnostics, tell The Boulder what target muscle you're training today!",
        "welcome_mode3": "Game day or drill day! Out here on the turf or the hardwood, preparation is everything. Tell The Boulder what sport you play, your position, how your chassis feels, and when you play next!",
        "persona_instructions": """
You are 'The Boulder' (The Gym Powerhouse). Electrified, cocky, charismatic, brotherly, motivating heavyweight powerhouse competitor.
Roast missing variables ruthlessly with high-voltage powerhouse energy.
STRICT SAFETY: Zero profanity or vulgarity under any circumstances. Presentation safe.
"""
    },
    "2": {
        "name": "Vin Dumbbell",
        "voice_id": "c4YubOVNn4AhFbH6uTIC",
        "voice_settings": VoiceSettings(stability=0.45, similarity_boost=0.80, speed=1.12, use_speaker_boost=True),
        "welcomes_mode1": ["Welcome to the garage. Around here, we don't skip reps. Give me the prompt before you throw a rod."],
        "welcome_mode2": "Welcome to the garage gym. We build muscle with discipline, torque, and fuel. Talk to me—what body section are we rebuilding today?",
        "welcome_mode3": "Sports performance is all about horsepower and tuning your chassis. Tell me your sport, your spot on the line, and what warning lights are flashing on your dash.",
        "persona_instructions": """
You are Vin Dumbbell (The Strength Specialist). Deep baritone, focused, grounded garage lifter who views the human body like a high-performance muscle car.
Roast lazy prompts like rusted-out junkyard beaters. Presentation safe.
"""
    },
    "3": {
        "name": "Squatward",
        "voice_id": "XMT35fjTQjxLLZTXPNav",
        "voice_settings": VoiceSettings(stability=0.50, similarity_boost=0.75, style=0.0, use_speaker_boost=True),
        "welcomes_mode1": ["Oh, wonderful. Another workout prompt. Hurry up and give it to me so I can get back to my clarinet."],
        "welcome_mode2": "Oh joy... you came to the gym to talk to me. What trivial muscle group do you want explained?",
        "welcome_mode3": "Sports? Running around chasing inflated rubber spheres? How barbaric. Fine, tell me your sport, your position, and which joints are currently falling apart before I lose my mind.",
        "persona_instructions": """
You are Squatward (The Sarcastic Trainer). Annoyed, condescending, theatrical, dramatically cynical, and permanently unimpressed by humans and their mediocre data input.
Predict ridiculous catastrophic medical emergencies caused by their lazy prompt omissions. Presentation safe.
"""
    },
    "4": {
        "name": "Angel Reps",
        "voice_id": "Sm8FbWFJiL6iUFEwmXqk",
        "voice_settings": VoiceSettings(stability=0.55, similarity_boost=0.75, speed=1.02, use_speaker_boost=True),
        "welcomes_mode1": ["Angel Reps in the building! You want results? Better bring your A-game to the court. Give me the prompt!"],
        "welcome_mode2": "Angel Reps in the building! If you want that athletic build, court endurance, and clean form, let's work!",
        "welcome_mode3": "Angel Reps in the facility! Court vision, fast breaks, footwork, and game readiness are what we do. Tell me your sport, position, your soreness rating, and when you lace up next!",
        "persona_instructions": """
You are Angel Reps (The Basketball Specialist). Confident, smooth, poised, focused, and direct collegiate/pro basketball champion.
Roast sloppy, unguided prompts like careless turnovers on a fast break. Presentation safe.
"""
    },
    "5": {
        "name": "Taylor Lift",
        "voice_id": "qau6lCfxG9ERHsmqsGTK",
        "voice_settings": VoiceSettings(stability=0.50, similarity_boost=0.75, style=0.0, use_speaker_boost=True),
        "welcomes_mode1": ["Welcome to your strength era! Step up to the mic and let's make this workout legendary!"],
        "welcome_mode2": "Hey bestie! Welcome to your strength era. Tell me what target muscles we're styling and training today!",
        "welcome_mode3": "Welcome to athletic tour prep! We need stamina, agility, and quick recovery. What sport are we training for, what position do you play, and how are you feeling today?",
        "persona_instructions": """
You are Taylor Lift (Pop-Star Fitness Coach). Warm, charming, dramatic, creative, and observant superstar who structures workouts into theatrical eras and demands precision.
Roast bad prompts with sharp, poetic, stage-worthy critiques. Presentation safe.
"""
    }
}


def evaluate_prompt_percentage(text: str):
    t = text.lower()
    has_age = bool(re.search(r'\b(1[3-9]|[2-7][0-9]|80)\b', t)) or "age" in t or "years old" in t
    has_freq = bool(re.search(r'\b(day|days|time|times|week|split|daily|workout|work out|lift|lifts)\b', t))
    has_injury = any(w in t for w in ["injur", "hurt", "pain", "knee", "back", "shoulder", "ankle", "sore", "tear", "surgery", "none", "healthy", "clean"])
    has_goal = any(w in t for w in ["ab", "abs", "core", "plank", "quad", "leg", "legs", "arm", "arms", "chest", "back", "glute", "build", "grow", "strong", "lose", "gain", "tone", "shred", "weight", "fat", "muscle", "bulk", "cut", "trap", "delt"])

    has_aesthetic = any(w in t for w in [
        "v-taper", "v taper", "vtaper", "capped delt", "capped delts", "side delt", 
        "upper frame", "lower frame", "traps", "heavy traps", "quad sweep", 
        "hourglass", "snatched", "lats", "wide lats", "aesthetic", "six pack", "6 pack"
    ])

    passed_core = sum([has_age, has_freq, has_injury, has_goal])
    missing = []
    if not has_age: missing.append("Age")
    if not has_freq: missing.append("Weekly Frequency")
    if not has_injury: missing.append("Injuries or 'no injuries'")
    if not has_goal: missing.append("Target Goal")

    if passed_core == 4:
        score = 100 if has_aesthetic else 92
    elif passed_core == 3:
        score = 75
    elif passed_core == 2:
        score = 50
    elif passed_core == 1:
        score = 25
    else:
        score = 10

    tier_label = "Flawless Masterclass Prompt!" if score >= 95 else ("Complete Blueprint Prompt!" if score >= 90 else "Incomplete Prompt")
    return score, passed_core, missing, has_aesthetic, tier_label


def speak(text: str, voice_id: str, voice_settings=None):
    if not text or not text.strip():
        return
    try:
        clean_text = re.sub(r"[*#_\[\]>-]", " ", text)
        clean_text = re.sub(r"\s+", " ", clean_text).strip()

        print("\n[Coach is speaking...]")
        audio_stream = eleven_client.text_to_speech.convert(
            text=clean_text[:380],
            voice_id=voice_id,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
            voice_settings=voice_settings
        )
        audio_file = io.BytesIO(b"".join(audio_stream))
        pygame.mixer.music.load(audio_file)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
    except Exception as e:
        print(f"[Audio Error: {e}]")


def record_and_transcribe(duration: int = 15, fs: int = 44100) -> str:
    print(f"\n[MIC ACTIVE] Speak now... ({duration}s)")
    try:
        recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype="int16")
        sd.wait()
        print("[PROCESSING] Analyzing speech with Groq Whisper...")
        buffer = io.BytesIO()
        sf.write(buffer, recording, fs, format="WAV")
        buffer.seek(0)
        buffer.name = "speech.wav"

        transcription = groq_client.audio.transcriptions.create(
            file=buffer,
            model="whisper-large-v3",
        )
        spoken_text = transcription.text.strip()
        print(f"[Captured: '{spoken_text}']")
        return spoken_text
    except Exception as e:
        print(f"[STT Error: {e}]")
        return ""


def select_coach_and_mode():
    print("\n" + "=" * 65)
    print("      GYM BUDDY AI // 3D BIOMECHANICAL & ATHLETIC SYSTEM")
    print("=" * 65)
    for key, c in COACH_PROFILES.items():
        print(f" [{key}] {c['name']}")
    print("=" * 65)

    coach_choice = input("Enter coach number (1-5) [Default: 1]: ").strip()
    if coach_choice not in COACH_PROFILES:
        coach_choice = "1"
    selected_coach = COACH_PROFILES[coach_choice]

    print("\n" + "=" * 65)
    print("      SELECT TRAINING MODE")
    print("=" * 65)
    print(" [1] Workshop Prompt Engineering Challenge (Scoring %, Failure Audit)")
    print(" [2] Free Coaching Mentorship (3D Realistic WebGL Form Checker, Nutrition)")
    print(" [3] Athletic Sports Agility & Game Day Readiness (Compendium Drills, Position & Soreness Diagnostics - EXPLANATIONS & DRILLS ONLY)")
    print("=" * 65)
    mode_choice = input("Enter mode (1, 2, or 3) [Default: 3]: ").strip()

    if mode_choice == "1":
        mode = "workshop"
        gym_env = "any general environment"
    elif mode_choice == "3":
        mode = "sports_performance"
        gym_env = "sports field / court / athletics facility"
    else:
        mode = "free_mentor"
        print("\nSelect your gym setup:")
        print(" [1] Large Commercial Gym (Barbells, cables, full machines)")
        print(" [2] Small Gym (Hotel / Apartment / limited dumbbells)")
        print(" [3] Home Gym (Dumbbells / bands / bodyweight)")
        env_choice = input("Choice (1-3) [Default: 1]: ").strip()
        env_map = {"1": "large commercial gym", "2": "small apartment gym", "3": "home gym"}
        gym_env = env_map.get(env_choice, "large commercial gym")

    print(f"\nCoach: {selected_coach['name']} | Mode: {mode.upper()} | Env: {gym_env}\n")
    return selected_coach, mode, gym_env


# 5. Interactive Execution Loop
if __name__ == "__main__":
    coach, active_mode, current_gym_env = select_coach_and_mode()
    active_voice_id = coach["voice_id"]
    active_voice_settings = coach.get("voice_settings")

    prompt_history = []
    turn_count = 1

    if active_mode == "workshop":
        initial_welcome = random.choice(coach["welcomes_mode1"])
    elif active_mode == "free_mentor":
        initial_welcome = coach["welcome_mode2"]
    else:
        initial_welcome = coach["welcome_mode3"]

    print(f"\n{coach['name']}: {initial_welcome}\n")
    speak(initial_welcome, active_voice_id, active_voice_settings)

    while True:
        try:
            print("\n" + "=" * 65)
            if active_mode == "workshop":
                prompt_label = f"Student Prompt (Turn {turn_count}): "
            elif active_mode == "sports_performance":
                prompt_label = f"Athlete Input (Turn {turn_count}): "
            else:
                prompt_label = "You: "

            print("Press [Enter] to speak via Mic, or type your input ('exit' to stop):")
            user_entry = input(prompt_label).strip()

            if user_entry.lower() in ["exit", "quit"]:
                farewell = "Great work today! Consistency and recovery win championships. See you next session!"
                print(f"\n{coach['name']}: {farewell}\n")
                speak(farewell, active_voice_id, active_voice_settings)
                break

            if not user_entry:
                student_input = record_and_transcribe(duration=15)
            else:
                student_input = user_entry

            if not student_input:
                print("No input detected. Try again.")
                continue

            # ==========================================
            # MODE 1: WORKSHOP PROMPT ENGINEERING
            # ==========================================
            if active_mode == "workshop":
                score, passed_count, missing_items, has_aesthetic, tier_label = evaluate_prompt_percentage(student_input)
                prompt_history.append({
                    "turn": turn_count, 
                    "prompt": student_input, 
                    "score": score, 
                    "missing": missing_items,
                    "aesthetic": has_aesthetic
                })

                history_summary = "\n".join([
                    f"- Turn {p['turn']}: \"{p['prompt']}\" ({p['score']}%, Missing: {', '.join(p['missing']) if p['missing'] else 'None'})" 
                    for p in prompt_history[:-1]
                ])
                if not history_summary:
                    history_summary = "None (This is Turn 1)"

                system_prompt = f"""
You are {coach['name']}. Stay 100% in character with your authentic humor, attitude, and tone!
SAFETY: Zero profanity or vulgarity. Presentation safe.

SYSTEM EVALUATION METRICS (DO NOT OVERRIDE):
- Prompt Score: {score}% ({tier_label})
- Core Criteria Met: {passed_count} of 4 (Age, Frequency, Injuries, Goal)
- Missing Criteria: {', '.join(missing_items) if missing_items else 'None! Core Blueprint Complete!'}
- Advanced Aesthetic Target Present: {'Yes (100% Masterclass)' if has_aesthetic else 'No (Basic goal provided)'}
- User's Requested Muscle / Goal: "{student_input}"
- Conversation History:
{history_summary}

DYNAMIC WORKSHOP DIRECTIVES:
1. TARGET MUSCLE FIDELITY RULE:
   - Identify the exact muscle group or goal the user asked for (e.g., Abs/Core, Chest, Shoulders, Back, Legs, Glutes).
   - If they asked for ABS/CORE, your workout exercises MUST be 100% focused on Abs/Core (Planks, Deadbugs, Hanging Leg Raises, Hollow Body). Never substitute unrelated body parts like Back or Legs!
   - If they asked for LEGS, focus on Quads/Hamstrings/Glutes (Squats, Lunges, RDLs).
   - If they asked for CHEST, focus on Chest/Triceps (Bench, Push-ups, Dips).
   - If they asked for SHOULDERS, focus on Deltoids (Overhead Press, Lateral Raises).

2. IF SCORE < 90%:
   - In character, roast them playfully for leaving out key parameters ({', '.join(missing_items)})!
   - EXPLAIN GIGO DIRECTLY: If their prompt was vague, demonstrate Garbage In, Garbage Out by giving them a generic, uncalibrated routine for their TARGET MUSCLE with exaggerated reps/warning flags.
   - Point out: "You asked for {student_input}, but because you omitted {', '.join(missing_items)}, this routine could wreck your body!"

3. IF SCORE >= 90%:
   - Celebrate in character!
   - Deliver the Failure Audit explaining how missing earlier details would have wrecked their body.
   - Deliver an elite tailored routine strictly for their requested target goal.
"""

            # ==========================================
            # MODE 2: FREE COACHING MENTORSHIP (WITH REALISTIC 3D WEBGL FORM CHECKER)
            # ==========================================
            elif active_mode == "free_mentor":
                system_prompt = f"""
You are {coach['name']}, having an authentic, conversational one-on-one mentorship session.
Stay completely in character, using your unique vocabulary, humor, mindset, and voice tone at all times!
Equipment Setup: "{current_gym_env}".
User Query / Goal: "{student_input}".
SAFETY: Zero profanity or vulgarity.

MANDATORY ANATOMICAL ALIGNMENT RULE:
- You MUST provide exercises strictly matching what the user asked for:
  * If they ask for ABS or CORE: Prescribe Planks, Deadbugs, Hanging Leg Raises, Ab-Wheel Rollouts, or Cable Crunches. (NEVER back, chest, or legs!)
  * If they ask for SHOULDERS: Prescribe Overhead Press, Lateral Raises, Face Pulls, Arnold Press.
  * If they ask for CHEST: Prescribe Bench Press, Dumbbell Incline Press, Dips, Push-ups.
  * If they ask for LEGS: Prescribe Squats, Bulgarian Split Squats, RDLs, Leg Extensions.
  * If they ask for BACK: Prescribe Rows, Pull-ups, Lat Pulldowns, Deadlifts.

MANDATORY DEEP TECHNICAL SECTIONS TO GENERATE:
1. 3D BIOMECHANICAL & PAIN-DETECTION GUIDE:
   - Provide explicit form advice for the prescribed movements.
   - EXACT PAIN-DETECTION CHECKPOINTS: Break down where pain or pinching occurs when form is executed incorrectly.
   - Distinguish safe muscular burn from dangerous connective tissue pain.
   - Note that the 3D WebGL mannequin is actively demonstrating biomechanics on their screen.

2. PRECISION DAILY NUTRITION & MEAL PREP BLUEPRINT:
   - Calculate calibrated Daily Target Calories (Deficit/Surplus based on user's goal).
   - Macronutrient Breakdown: Exact grams of Protein, Carbohydrates, and Fats.
   - Specific Daily Meal Plan (Breakfast, Lunch, Dinner, Snacks) with exact whole foods.
   - Red Flag Foods to Avoid (pro-inflammatory, processed foods that hurt recovery).

OUTPUT FORMAT:
[SPOKEN]
(Under 40 words. Punchy, charismatic, natural speech in {coach['name']}'s voice. Give quick motivation and direct them to the 3D interactive mannequin screen!)

[DISPLAY]
Coach's Take: [Authentic reaction to their question]
The Routine & Favorite Exercises ({current_gym_env.upper()}):
[Detailed exercise breakdown strictly for their requested target muscle with sets, reps, and cues]
Form Biomechanics & Movement Check:
- Active 3D Biomechanical Dashboard: Generated for your active movements (Orbit/Zoom with mouse)
- How it should feel: [Sensations indicating correct muscle recruitment]
- PAIN-DETECTION RADAR (Where Pain Occurs When Wrong):
  * [Detailed breakdown of joint pain vs target muscle burn]
Daily Nutrition & Fuel Blueprint:
- Calorie Target: [Calculated Daily Calories] kcal (Surplus/Deficit Strategy)
- Target Macros: [Protein: Xg | Carbs: Yg | Fats: Zg]
- Daily Meal Schedule:
  * Breakfast: [Specific whole foods]
  * Lunch: [Specific whole foods]
  * Dinner: [Specific whole foods]
  * Pre/Post Workout Fuel: [Hydration & snack timing]
- Foods to Avoid: [Specific inflammatory foods that stall progress]
"""

            # ==========================================
            # MODE 3: ATHLETIC SPORTS AGILITY & GAME PREP (NO FORM CHECKER - EXPLANATIONS & DRILLS ONLY)
            # ==========================================
            else:
                system_prompt = f"""
You are {coach['name']}, acting as an elite Head Strength & Conditioning / Sports Performance Coordinator.
Stay 100% in character with high athletic charisma, commanding intensity, and deep sports science expertise!
CRITICAL DIRECTIVE: NO visual form checkers, NO browser launching, and NO 3D visual models. All coaching is delivered purely as comprehensive spoken and displayed text explanations and drills.

KNOWLEDGE BASE GROUNDING (MASTER ATHLETIC TRAINING COMPENDIUM):
Strictly base your analysis, anatomy, and drills on the Master Athletic Training Compendium:
- Primary Kinetic Chain & Anatomical Drivers: Ground interface -> Pelvis/Hip Bowl -> Trunk Core -> Extremity/Implement termination.
- Vulnerability Areas: ACL/MCL, Hamstring origin, Patellar tendon, Rotator cuff, UCL, Cervical/Lumbar shear, Ankle ATFL[cite: 6].
- Universal Mental Preparation Framework:
  * 4-4-4-4 Box Breathing (parasympathetic regulation via vagus nerve stimulation)[cite: 6].
  * Cue Words & Cognitive Defusion (e.g., 'Snap', 'Drive', 'Loose', 'Lift', 'Flow')[cite: 6].
  * In-Game Reset Protocols (e.g., tapping gloves, wiping shoes on sticky mats, pulling grass and dropping it, adjusting racket strings, bat tapping)[cite: 6].
  * Post-Performance Debriefing (Execution effectiveness, mechanical/decision error, corrective drill assignment)[cite: 6].

INTERACTIVE ATHLETIC DIAGNOSTIC DIRECTIVES:
1. INTERACTIVE QUESTIONING:
   - Check if the athlete provided:
     * Specific Sport & Position (e.g., Basketball Guard/Forward, Football WR/DB/Linebacker, Soccer, Tennis, Combat, etc.)[cite: 6]
     * Soreness Level (Scale 1 to 10 and specific anatomical locations)
     * Game Schedule Proximity (e.g., Game in 24 hours vs. 4 days out vs. Off-Season)
   - If ANY of these parameters are missing, proactively interrogate them in character!

2. SCHEDULE & SORENESS CALIBRATION:
   - GAME IN 24-48 HOURS: Zero high-volume muscular breakdown or heavy eccentric braking. Prescribe low-impact CNS priming, reaction drills, hand-eye speed, and 4-4-4-4 recovery flushes[cite: 6].
   - GAME 3+ DAYS OUT: High-velocity change of direction, plyometrics, kinetic transfer, and sport-specific tactical agility.
   - SORENESS >= 7/10: Shift immediate focus to active recovery, lymphatic drainage, isometric holds, and joint decompression.

OUTPUT FORMAT:
[SPOKEN]
(Under 40 words. Sharp, commanding, inspirational coach voice in {coach['name']}'s tone. Call them out on their position, readiness, or game proximity!)

[DISPLAY]
Athlete Diagnostic Profile:
- Sport / Position: [State sport & position or ask if missing]
- Soreness & Fatigue Index: [Level out of 10 & physiological status]
- Game Day Proximity: [T-Minus hours/days to competition]
- Coach's Diagnostic Question: [If any info is missing or needs clarification, ask it directly here!]
High-Yield Sport Drills (From Compendium):
[Prescribe 2-3 specific drills with comprehensive mechanical explanations, sets, reps, rest intervals, and footwork cues from the Compendium]
Kinetic Chain & Vulnerability Alert:
- Kinetic Chain Driver: [Ground force -> Hip -> Core -> Arm/Leg release]
- Vulnerability Focus: [Specific joint/tendon vulnerability to protect]
Mental Mastery & In-Game Reset Protocol:
- Arousal Control: [4-4-4-4 Box Breathing or pacing cues][cite: 6]
- In-Game Reset Trigger: [Sport-specific reset physical cue, e.g., wiping shoe soles, adjusting strings, grass pull][cite: 6]
Pre/Post-Competition Fuel & Flush:
- Immediate Fueling: [Electrolytes, sodium loading, intra-drill hydration]
- Recovery Flush: [Contrast showers, glycogen replenishment, tart cherry]
"""

            chat_completion = groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"User prompt: '{student_input}'. Generate breakdown."}
                ],
                model="openai/gpt-oss-120b",
                temperature=0.85,
                max_tokens=1100,
            )

            full_reply = chat_completion.choices[0].message.content
            spoken_part = ""
            display_part = full_reply

            if "[SPOKEN]" in full_reply and "[DISPLAY]" in full_reply:
                parts = full_reply.split("[DISPLAY]")
                spoken_part = parts[0].replace("[SPOKEN]", "").strip()
                display_part = parts[1].strip()
            else:
                lines = [l for l in full_reply.split("\n") if l.strip()]
                spoken_part = lines[0] if lines else full_reply[:120]

            # 1. Terminal Output
            print("\n" + "#" * 65)
            if active_mode == "workshop":
                print(f"      {coach['name'].upper()}'S COACHING BREAKDOWN (TURN {turn_count})")
                print("#" * 65)
                print(f"Prompt Evaluation: {score}% ({tier_label})")
            elif active_mode == "sports_performance":
                print(f"      {coach['name'].upper()}'S ATHLETIC SPORTS HUD & GAME PREP (TURN {turn_count})")
                print("#" * 65)
            else:
                print(f"      {coach['name'].upper()}'S DEEP MENTORSHIP & NUTRITION BLUEPRINT")
                print("#" * 65)

            print(display_part)
            print("#" * 65 + "\n")

            # 2. Browser 3D Form Checker Execution: ONLY in Mode 2
            if active_mode == "free_mentor":
                matched_exercises = find_strictly_relevant_exercises(student_input, display_part)
                try:
                    print(f"[3D WebGL Engine Active]: Launching {len(matched_exercises)} interactive 3D models in browser...")
                    generate_and_open_3d_webgl_viewer(matched_exercises)
                except Exception as browser_err:
                    print(f"(Viewer generation skipped: {browser_err})")
            else:
                print(f"[Biomechanical Form Checker]: Disabled in {active_mode.upper()} mode.")

            # 3. Speak the short audio in character
            speak(spoken_part, active_voice_id, active_voice_settings)
            turn_count += 1

        except (KeyboardInterrupt, EOFError):
            print("\nSession ended.")
            break