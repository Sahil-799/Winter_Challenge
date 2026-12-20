import json
from pathlib import Path
from math import isfinite
root = Path(__file__).parent

def run(event, context):
    if event.get("httpMethod") == "GET":
        html = (root/"index.html").read_text(encoding="utf8")
        script = (root/"app.js").read_text(encoding="utf8")
        html = html.replace('<script src="app.js"></script>', '<script>'+script+'</script>')
        return {"statusCode":200,"headers":{"Content-Type":"text/html; charset=utf-8"},"body":html}
    try:
        hours = json.loads(event["body"])
        if not isinstance(hours,list) or not 1 <= len(hours) <= 24:
            raise ValueError()
        scores = []
        for row in hours:
            t,w = float(row["t"]), float(row["w"])
            if not (isfinite(t) and isfinite(w) and -100 <= t <= 70 and 0 <= w <= 500):
                raise ValueError()
            scores.append(round(1 + max(0,15-t)*0.5 + 0.1*w,2))
        return {"statusCode":200,"headers":{"Content-Type":"application/json"},"body":json.dumps(scores)}
    except (KeyError, TypeError, ValueError, OverflowError):
        return {"statusCode":400,"body":"Invalid hourly data"}
