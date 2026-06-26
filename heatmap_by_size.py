
import pandas as pd
import matplotlib.pyplot as plt

def make_heatmap(csv_file, title):
    df = pd.read_csv(csv_file)

    heat = (
        df.groupby("modelo")[[
            "small_accuracy_dataset",
            "medium_accuracy_dataset",
            "medium_big_accuracy_dataset",
            "big_accuracy_dataset"
        ]]
        .mean()
        .round(1)
    )

    fig, ax = plt.subplots(figsize=(8, 5))

    im = ax.imshow(
        heat.values,
        vmin=0,
        vmax=100,
        aspect="auto"
    )

    ax.set_xticks(range(len(heat.columns)))
    ax.set_xticklabels(
        ["Small", "Medium", "Medium-Big", "Big"]
    )

    ax.set_yticks(range(len(heat.index)))
    ax.set_yticklabels(heat.index)

    for i in range(len(heat.index)):
        for j in range(len(heat.columns)):
            ax.text(
                j,
                i,
                f"{heat.iloc[i, j]:.1f}",
                ha="center",
                va="center",
                fontsize=8
            )

    plt.colorbar(im, ax=ax, label="Accuracy (%)")
    plt.title(title)
    plt.tight_layout()
    plt.show()

make_heatmap("pro_category_resultado_todos_dn.csv","Propositional - Accuracy by Proof Length")
make_heatmap("fol_category_resultado_todos_dn.csv","FOL - Accuracy by Proof Length")
