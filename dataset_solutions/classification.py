import json
import re
import pandas as pd

FILES = [
    "pre_solutions_119.jsonl",
    "pro_solution_164.jsonl"
]

# =========================================
# FAIXAS
# =========================================

ranges = [
    (1, 5),
    (6, 10),
    (11, 15),
    (16, 37)
]

# =========================================
# PROCESSAR ARQUIVOS
# =========================================

for file_name in FILES:

    results = []

    with open(file_name, "r", encoding="utf-8") as f:

        for idx, line in enumerate(f):

            line = line.strip()

            if not line:
                continue

            try:
                data = json.loads(line)

            except json.JSONDecodeError:

                print(
                    f"ERRO JSON em {file_name} linha {idx+1}"
                )

                continue

            problem = data.get("problem", "")
            answer = data.get("answer", "")

            # =========================================
            # PEGAR PROOF
            # =========================================

            match = re.search(
                r"<proof>(.*?)</proof>",
                answer,
                re.DOTALL
            )

            if not match:
                continue

            proof = match.group(1).strip()

            # =========================================
            # CONTAR PASSOS
            # =========================================

            matches = [

                re.findall(
                    r'\d+(?=\.)',
                    ln
                )[-1]

                for ln in proof.splitlines()

                if re.findall(
                    r'\d+(?=\.)',
                    ln
                )
            ]

            if not matches:
                continue

            last_step = int(matches[-1])

            # =========================================
            # CONTAR PREMISSAS
            # =========================================

            qtd_pre = len(
                re.findall(r'\bpre\b', proof)
            )

            # =========================================
            # TAMANHO REAL DA SOLUÇÃO
            # =========================================

            size = last_step - qtd_pre

            # =========================================
            # CONTAR BLOCOS
            # =========================================

            parenteses = len(
                re.findall(r'{', proof)
            )

            # =========================================
            # SALVAR
            # =========================================

            results.append({

                "arquivo": file_name,
                "indice": idx,

                "problem": problem,
                "answer": answer,

                "qtd_pre": qtd_pre,
                "size": size,
                "parenteses": parenteses
            })

    # =========================================
    # DATAFRAME
    # =========================================

    df = pd.DataFrame(results)

    # =========================================
    # ORDENAR POR TAMANHO
    # =========================================

    df_sorted = df.sort_values(
        by="size",
        ascending=True
    )

    # =========================================
    # LIMPAR NOME
    # =========================================

    clean_name = (
        file_name
        .replace("/", "_")
        .replace(".jsonl", "")
    )

    # =========================================
    # PRINTAR PROBLEMAS POR FAIXA
    # =========================================

    for start, end in ranges:

        print("\n" + "=" * 80)

        print(
            f"PROBLEMS WITH SOLUTION SIZE {start}-{end}"
        )

        print("=" * 80)

        subset = df_sorted[
            (df_sorted["size"] >= start)
            & (df_sorted["size"] <= end)
        ]

        for _, row in subset.iterrows():

            print(f"\nSIZE: {row['size']}")

            print(
                f"PROBLEM: {row['problem']}"
            )

    # =========================================
    # SALVAR TXT
    # =========================================

    ranges_txt_name = (
        f"problem_ranges_{clean_name}.txt"
    )

    with open(
        ranges_txt_name,
        "w",
        encoding="utf-8"
    ) as out:

        for start, end in ranges:

            out.write("\n")

            out.write(
                "=" * 80 + "\n"
            )

            out.write(
                f"PROBLEMS WITH SOLUTION SIZE {start}-{end}\n"
            )

            out.write(
                "=" * 80 + "\n\n"
            )

            subset = df_sorted[
                (df_sorted["size"] >= start)
                & (df_sorted["size"] <= end)
            ]

            for _, row in subset.iterrows():
                out.write(
                    f"PROBLEM: {row['problem']}\n"
                )

    print(
        f"\n✅ Salvo em {ranges_txt_name}"
    )
