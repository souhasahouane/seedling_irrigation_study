"""Analyse des données : exploration, nettoyage, statistiques et graphiques."""
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"


def load():
    growth = pd.read_csv(ROOT / "data" / "growth_measurements.csv")
    water = pd.read_csv(ROOT / "data" / "irrigation_log.csv")
    return growth, water


def explore(df):
    print(df.head(), "\n")
    print(df.dtypes, "\n")
    print("Valeurs manquantes :\n", df.isna().sum())
    print("Doublons (plante, jour) :", df.duplicated(["plant_id", "day"]).sum())


def clean(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ["day", "height_cm", "leaf_count"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["group"] = df["group"].str.strip().str.upper()
    df["plant_id"] = df["plant_id"].str.strip().str.upper()
    dup = df.duplicated(["plant_id", "day"], keep=False)
    if dup.any():
        raise ValueError(f"Doublons à corriger dans le CSV :\n{df[dup]}")
    # Une mesure absente reste absente : on n'invente aucune valeur.
    df = df.dropna(subset=["height_cm", "leaf_count"], how="all")
    if df.empty:
        raise SystemExit("Aucune mesure : remplissez data/growth_measurements.csv")
    return df.sort_values(["group", "plant_id", "day"])


def daily_summary(df):
    return df.groupby(["group", "day"]).agg(
        n=("height_cm", "count"),
        height_mean=("height_cm", "mean"),
        height_sd=("height_cm", "std"),
        leaves_mean=("leaf_count", "mean"),
    ).round(2)


def growth_per_plant(df):
    rows = []
    for (group, plant), p in df.dropna(subset=["height_cm"]).groupby(["group", "plant_id"]):
        p = p.sort_values("day")
        duration = p["day"].iloc[-1] - p["day"].iloc[0]
        gain = p["height_cm"].iloc[-1] - p["height_cm"].iloc[0]
        rows.append({"group": group, "plant_id": plant, "last_day": p["day"].iloc[-1],
                     "growth_cm": gain,
                     "rate_cm_per_day": gain / duration if duration else np.nan})
    return pd.DataFrame(rows)


def save(name):
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=200)
    plt.close()


def plots(df, growth):
    FIG.mkdir(exist_ok=True)
    order = ["A", "B", "C"]
    for col, label, name in [("height_cm", "Hauteur moyenne (cm)", "1_hauteur.png"),
                             ("leaf_count", "Nombre moyen de feuilles", "2_feuilles.png")]:
        sns.lineplot(data=df, x="day", y=col, hue="group", hue_order=order,
                     marker="o", errorbar="sd")
        plt.xlabel("Jour"); plt.ylabel(label); plt.title(label + " (± écart-type)")
        save(name)
    sns.boxplot(data=df, x="day", y="height_cm", hue="group", hue_order=order)
    plt.xlabel("Jour"); plt.ylabel("Hauteur (cm)"); plt.title("Hauteur par groupe")
    save("3_boxplot.png")
    sns.barplot(data=growth, x="group", y="growth_cm", order=order, errorbar="sd")
    plt.xlabel("Groupe"); plt.ylabel("Croissance (cm)")
    plt.title("Croissance moyenne (première à dernière mesure)")
    save("4_croissance.png")


def main():
    raw, water = load()
    explore(raw)
    df = clean(raw)
    summary = daily_summary(df)
    growth = growth_per_plant(df)
    print(summary)
    print(growth)
    print(growth.groupby("group")[["growth_cm", "rate_cm_per_day", "last_day"]].mean().round(2))
    water["water_ml"] = pd.to_numeric(water["water_ml"], errors="coerce")
    print("Eau totale par groupe (ml) :", water.groupby("group")["water_ml"].sum().to_dict())
    plots(df, growth)


if __name__ == "__main__":
    main()
