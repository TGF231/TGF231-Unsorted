import random
from sympy import isprime
import ttkbootstrap as ttk
from ttkbootstrap.constants import *


def calcular_probabilidades(numeros_restantes):
    """Calcula as probabilidades com base nos números restantes."""
    pares = [n for n in numeros_restantes if n % 2 == 0]
    impares = [n for n in numeros_restantes if n % 2 != 0]
    primos = [n for n in numeros_restantes if isprime(n)]
    multiplos_2 = [n for n in numeros_restantes if n % 2 == 0]
    multiplos_5 = [n for n in numeros_restantes if n % 5 == 0]

    total = len(numeros_restantes)
    return {
        "par": len(pares) / total,
        "impar": len(impares) / total,
        "primo": len(primos) / total,
        "multiplo_2": len(multiplos_2) / total,
        "multiplo_5": len(multiplos_5) / total,
    }


def iniciar_sorteio():
    try:
        quantidade_numeros = int(entry_qtd.get())
        if quantidade_numeros < 1 or quantidade_numeros > 60:
            raise ValueError

        # Limpa a tabela antes de iniciar o sorteio
        for row in tree.get_children():
            tree.delete(row)

        numeros_restantes = list(range(1, 61))
        numeros_sorteados = []

        def sortear_proximo(numero_atual):
            if numero_atual < quantidade_numeros:
                # Contagem regressiva
                countdown_label["text"] = f"Sorteando número {numero_atual + 1}"
                root.after(100, lambda: atualizar_contagem(1, numero_atual))
            else:
                countdown_label["text"] = "Sorteio concluído!"

        def atualizar_contagem(contador, numero_atual):
            if contador > 0:
                countdown_label["text"] = f"Sorteando número {numero_atual + 1}"
                root.after(100, lambda: atualizar_contagem(contador - 1, numero_atual))
            else:
                revelar_numero(numero_atual)

        def revelar_numero(numero_atual):
            numero_sorteado = random.choice(numeros_restantes)
            numeros_sorteados.append(numero_sorteado)
            numeros_restantes.remove(numero_sorteado)

            probabilidades = calcular_probabilidades(numeros_restantes)

            # Atualiza a tabela com delay
            tree.insert(
                "",
                "end",
                values=(
                    numero_sorteado,
                    f"{probabilidades['par']:.2%}",
                    f"{probabilidades['impar']:.2%}",
                    f"{probabilidades['primo']:.2%}",
                    f"{probabilidades['multiplo_2']:.2%}",
                    f"{probabilidades['multiplo_5']:.2%}",
                ),
            )
            # Passa para o próximo número
            sortear_proximo(numero_atual + 1)

        # Inicia o sorteio
        sortear_proximo(0)

    except ValueError:
        countdown_label["text"] = "Por favor, insira um número válido entre 1 e 60."


# Configuração da janela principal
root = ttk.Window(themename="superhero")  # Escolha um tema disponível
root.title("Simulador de Sorteio")
root.geometry("700x550")
root.resizable(False, False)

# Frame superior para entrada de dados
frame_top = ttk.Frame(root, padding=10)
frame_top.pack(fill=X, pady=10)

label_qtd = ttk.Label(frame_top, text="Quantidade de números a sortear:")
label_qtd.pack(side=LEFT, padx=(0, 10))

entry_qtd = ttk.Entry(frame_top, width=10)
entry_qtd.pack(side=LEFT)
entry_qtd.insert(0, "6")

btn_sortear = ttk.Button(frame_top, text="Iniciar Sorteio",bootstyle=SUCCESS, command=iniciar_sorteio)
btn_sortear.pack(side=LEFT, padx=(10, 0))

# Frame para a tabela de resultados
frame_table = ttk.Frame(root, padding=10)
frame_table.pack(fill=BOTH, expand=True)

columns = ("Sorteado", "Par", "Ímpar", "Primo", "x2", "x5")
tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=15, bootstyle=INFO)
tree.pack(side=LEFT, fill=BOTH, expand=True)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=100, anchor=CENTER)

# Scrollbar para a tabela
scrollbar = ttk.Scrollbar(frame_table, orient=VERTICAL, command=tree.yview)
scrollbar.pack(side=RIGHT, fill=Y)
tree.configure(yscrollcommand=scrollbar.set)

# Label para a contagem regressiva
countdown_label = ttk.Label(root, text="", font=("Arial", 14))
countdown_label.pack(pady=10)

# Inicia o loop principal
root.mainloop()
