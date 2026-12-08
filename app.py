"""Aplikasi web PadiGrow: Flask + renderer Pycairo."""
from flask import Flask, Response, abort, jsonify, render_template, request, url_for

from config import CHECK_GUIDE, NOTE, STAGES, classify_height
from renderer import render_check_png, render_png

app = Flask(__name__)
_stage_cache = {}
_check_cache = {}


def get_render(key):
    if key not in STAGES:
        abort(404)
    if key not in _stage_cache:
        _stage_cache[key] = render_png(STAGES[key])
    return _stage_cache[key]


def parse_height(value):
    try:
        height = float(value)
    except (TypeError, ValueError):
        abort(400, description="Tinggi padi harus berupa angka.")
    if not 5 <= height <= 120:
        abort(400, description="Tinggi padi harus berada pada rentang 5–120 cm.")
    return round(height, 1)


def get_check_render(height_cm, show_bbox=False):
    stage_key = classify_height(height_cm)
    cache_key = (stage_key, height_cm, bool(show_bbox))
    if cache_key not in _check_cache:
        _check_cache[cache_key] = render_check_png(
            STAGES[stage_key],
            height_cm=height_cm,
            water_cm=CHECK_GUIDE[stage_key]["water_visual_cm"],
            water_label=CHECK_GUIDE[stage_key]["water_visual_label"],
            show_bbox=show_bbox,
        )
        # Jaga cache tetap terbatas saat slider sering digerakkan.
        if len(_check_cache) > 80:
            _check_cache.pop(next(iter(_check_cache)))
    return _check_cache[cache_key]


@app.route("/")
def index():
    return render_template("index.html", stages=STAGES, note=NOTE)


@app.route("/api/stage/<key>")
def stage_info(key):
    _, tree = get_render(key)
    stage = STAGES[key]
    return jsonify(
        key=key,
        title=stage["title"],
        info=stage["info"],
        visual=stage["visual"],
        tree="\n".join(tree),
    )


@app.route("/render/<key>.png")
def stage_png(key):
    png, _ = get_render(key)
    return Response(png, mimetype="image/png", headers={"Cache-Control": "public, max-age=3600"})


@app.route("/api/check")
def check_info():
    height_cm = parse_height(request.args.get("height_cm", "60"))
    show_bbox = request.args.get("bbox", "0") == "1"
    stage_key = classify_height(height_cm)
    stage = STAGES[stage_key]
    guide = CHECK_GUIDE[stage_key]
    _, tree = get_check_render(height_cm, show_bbox)

    photos = [
        url_for("static", filename=f"images/padi/{stage_key}_1.jpg"),
        url_for("static", filename=f"images/padi/{stage_key}_2.jpg"),
    ]
    render_url = url_for(
        "check_png",
        height_cm=height_cm,
        bbox=1 if show_bbox else 0,
    )
    return jsonify(
        height_cm=height_cm,
        stage_key=stage_key,
        title=stage["title"],
        age=guide["age"],
        standard_height=guide["standard_height"],
        info=stage["info"],
        visual=stage["visual"],
        visual_detail=guide["visual_detail"],
        nutrition_title=guide["nutrition_title"],
        nutrition=guide["nutrition"],
        water_title=guide["water_title"],
        water=guide["water"],
        water_visual_label=guide["water_visual_label"],
        photos=photos,
        render_url=render_url,
        tree="\n".join(tree),
    )


@app.route("/render/check.png")
def check_png():
    height_cm = parse_height(request.args.get("height_cm", "60"))
    show_bbox = request.args.get("bbox", "0") == "1"
    png, _ = get_check_render(height_cm, show_bbox)
    return Response(png, mimetype="image/png", headers={"Cache-Control": "no-store"})


if __name__ == "__main__":
    app.run(debug=True)
