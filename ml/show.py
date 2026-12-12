"""Print the metrics tables from results.json."""
import json
r = json.load(open("results.json"))["metrics"]
def show(res, title):
    print(f"\n== {title}   (MAE t/ha, MAPE %, R2, n)")
    for c in ["Rice", "Ragi", "Maize", "Sugarcane"]:
        print(f"{c:10s}", "  ".join(f"{k}: {v[c]['MAE']}/{v[c]['MAPE']}/{v[c]['R2']}/{v[c]['n']}" for k, v in res.items()))
    print("all-crop MAPE", {k: v["all_MAPE"] for k, v in res.items()})
show(r["rolling_origin_2003_2009"], "rolling origin 2003-2009")
show(r["test_2021_23_trained_on_1998_2009"], "test 2021-23")
for y, v in r["test_by_year"].items():
    show(v, "test " + y)
