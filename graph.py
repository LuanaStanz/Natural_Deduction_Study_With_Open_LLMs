import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("resultado_final_de_todos_dn.csv")

ordem_simple = ["S0","S1","S2","S3","S5"]
ordem_complete = ["C0","C1","C2","C3","C5"]

cores = {
    "gpt-oss-120b": "#000000",      # preto
    "gpt-oss-20b": "#E41A1C",       # vermelho forte
    "phi-4": "#377EB8",             # azul
    "qwen3-32b": "#4DAF4A",         # verde
    "qwen3.5-35b-a3b": "#FF7F00",   # laranja
    "google_gemma-4-26b-a4b": "#984EA3", # roxo
    "mistral-small-3.2-24b-instruct-2506": "#A65628" # marrom
}

for tipo in ["PRO", "PRE"]:

    plt.figure(figsize=(12, 7))

    df_tipo = df[df["tipo"] == tipo]

    for modelo in df_tipo["modelo"].unique():

        df_modelo = df_tipo[df_tipo["modelo"] == modelo]

        simple = (
            df_modelo[df_modelo["tag"].isin(ordem_simple)]
            .set_index("tag")
            .reindex(ordem_simple)
        )

        complete = (
            df_modelo[df_modelo["tag"].isin(ordem_complete)]
            .set_index("tag")
            .reindex(ordem_complete)
        )

        x = [0,1,2,3,5]

        # Simple = pontilhado
        plt.plot(
            x,
            simple["percentual_acerto"],
            '--',
            color=cores[modelo],
            linewidth=2,
            alpha=0.8,
            label=f"{modelo} (Simple)"
        )

        # Complete = contínuo
        plt.plot(
            x,
            complete["percentual_acerto"],
            '-',
            color=cores[modelo],
            linewidth=3,
            label=f"{modelo} (Complete)"
        )

    plt.xticks([0,1,2,3,5])
    plt.xlabel("Number of Few-Shot Examples")
    plt.ylabel("Accuracy (%)")
    plt.title(f"{tipo}: Accuracy vs Number of Few-Shot Examples")

    plt.grid(alpha=0.3)

    plt.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left",
        fontsize=8
    )

    plt.tight_layout()
    plt.show() #Dashed lines represent Simple prompts and solid lines represent Complete prompts.
