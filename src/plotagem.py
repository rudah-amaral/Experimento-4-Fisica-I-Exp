import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configurações do Seaborn
sns.set_theme(
  rc = {
    "figure.figsize": (8, 8),
    "pgf.texsystem": "pdflatex",
    "font.family": "serif",
    "text.usetex": True,
    "pgf.rcfonts": False,
    "legend.fontsize": 50
  },
)
sns.set(style = "ticks", font_scale = 0.9)
palette = sns.color_palette("Set2", n_colors = 4)
sns.set_palette(palette)
mpl.use("pgf")

# Extração da paleta de cores
rgb_normalized = list(palette)  
b_color      = rgb_normalized[0]
a_color      = rgb_normalized[1]
before_color = rgb_normalized[2]
after_color  = rgb_normalized[3]

titulos = [
    "Massas Iguais Colisão Direta",
    "Massas Iguais Colisão Indireta",
    "Massas Diferentes Colisão Direta",
    "Massas Diferentes Colisão Indireta",
]

for idx, titulo in enumerate(titulos):
    amostras = pd.read_excel(
        "../dados/Experimento 4.xlsx",
        sheet_name = idx,
        usecols = "A:G",
        names = [ "t", "Ax", "Ay", "Bx", "By", "delta", "colisão" ],
        # skiprows = 21
    )

    regressoes = pd.read_excel(
        "../dados/Experimento 4.xlsx",
        sheet_name = idx,
        usecols = "I:S",
        names = [
            "corpo", "massa", "quando",
            "vx", "delta_vx",
            "x0", "delta_x0",
            "vy", "delta_vy",
            "y0", "delta_y0"
        ],
    ).dropna()

    fig, axs = plt.subplots(
        2,
        2,
        sharex = True,
        sharey = True,
    )

#                                SCATTER PLOTS

    ax = sns.scatterplot(
        data = amostras,
        x = amostras["t"],
        y = amostras["Ax"],
        label = "Corpo A",
        ax = axs[0][0],
        zorder = 40,
        s = 20,
        color = a_color,
        alpha = 0.8,
    )

    ay = sns.scatterplot(
        data = amostras,
        x = amostras["t"],
        y = amostras["Ay"],
        label = "Corpo A",
        ax = axs[0][1],
        zorder = 40,
        s = 20,
        color = a_color,
        alpha = 0.8,
    )

    bx = sns.scatterplot(
        data = amostras,
        x = amostras["t"],
        y = amostras["Bx"],
        label = "Corpo B",
        ax = axs[1][0],
        zorder = 40,
        s = 20,
        color = b_color,
        alpha = 0.8,
    )

    by = sns.scatterplot(
        data = amostras,
        x = amostras["t"],
        y = amostras["By"],
        label = "Corpo B",
        ax = axs[1][1],
        zorder = 40,
        s = 20,
        color = b_color,
        alpha = 0.8,
    )

    ax.errorbar(
        x = amostras["t"],
        y = amostras["Ax"],
        yerr = amostras["delta"],
        fmt = "none",
        ecolor = "black",
        elinewidth = 1,
        capsize = 2,
        alpha = 0.7,
        zorder = 20,
    )

    bx.errorbar(
        x = amostras["t"],
        y = amostras["Bx"],
        yerr = amostras["delta"],
        fmt = "none",
        ecolor = "black",
        elinewidth = 1,
        capsize = 2,
        alpha = 0.7,
        zorder = 20,
    )

    ay.errorbar(
        x = amostras["t"],
        y = amostras["Ay"],
        yerr = amostras["delta"],
        fmt = "none",
        ecolor = "black",
        elinewidth = 1,
        capsize = 2,
        alpha = 0.7,
        zorder = 20,
    )

    by.errorbar(
        x = amostras["t"],
        y = amostras["By"],
        yerr = amostras["delta"],
        fmt = "none",
        ecolor = "black",
        elinewidth = 1,
        capsize = 2,
        alpha = 0.7,
        zorder = 20,
    )

#                                  REGRESSÕES

    for index, row in regressoes.iterrows():
        regression_samples = amostras[amostras["colisão"] == row["quando"]]

        if row["corpo"] == "A":
            target_row = 0
        else:
            target_row = 1

        if row["quando"] == "antes":
            target_color = before_color
        else:
            target_color = after_color

        predicted_x_position = regression_samples[row["corpo"] + "x"]
        predicted_y_position = regression_samples[row["corpo"] + "y"]

        ssr_x = ((row["vx"] * regression_samples["t"] + row["x0"] - predicted_x_position.mean()) ** 2).sum()
        sst_x = ((predicted_x_position - predicted_x_position.mean()) ** 2).sum()
        r2_x = ssr_x / sst_x

        ssr_y = ((row["vy"] * regression_samples["t"] + row["y0"] - predicted_y_position.mean()) ** 2).sum()
        sst_y = ((predicted_y_position - predicted_y_position.mean()) ** 2).sum()
        r2_y = ssr_y / sst_y

        chi2_x = (((predicted_x_position - row["x0"] - row["vx"] * regression_samples["t"]) / regression_samples["delta"]) ** 2).sum()
        chi2_y = (((predicted_y_position - row["y0"] - row["vy"] * regression_samples["t"]) / regression_samples["delta"]) ** 2).sum()

        line_x = amostras["t"].iloc[[0, -1]]
        line_x.iloc[0] -= .1
        line_x.iloc[1] += .1

        regressao_x_label = \
            f"$x = {round(row['x0'], 3)} + {round(row['vx'], 3)}t$\n" + \
            f"$R^2 = {round(r2_x, 3)}; \\chi^2 = {round(chi2_x, 3)}$"
        regressao_x = sns.lineplot(
            x = line_x,
            y = line_x * row["vx"] + row["x0"],
            ax = axs[target_row][0],
            label = regressao_x_label,
            color = target_color,
            zorder = 10,
        )

        regressao_y_label = \
            f"$y = {round(row['y0'], 3)} + {round(row['vy'], 3)}t$\n" + \
            f"$R^2 = {round(r2_y, 3)}; \\chi^2 = {round(chi2_y, 3)}$"
        regressao_y = sns.lineplot(
            x = line_x,
            y = line_x * row["vy"] + row["y0"],
            ax = axs[target_row][1],
            label = regressao_y_label,
            color = target_color,
            zorder = 10,
        )

#                           CONFIGURAÇÕES DO GRÁFICO

    axs[1][0].set_xlabel("t (s)")
    axs[1][1].set_xlabel("t (s)")

    axs[0][0].set_ylabel("x (mm)")
    axs[0][1].set_ylabel("y (mm)")
    axs[0][1].yaxis.get_label().set_visible(True)
    axs[1][0].set_ylabel("x (mm)")
    axs[1][1].set_ylabel("y (mm)")
    axs[1][1].yaxis.get_label().set_visible(True)

    fig.tight_layout()

    for ax in axs:
        # Adiciona a grade.
        ax[0].grid(True, which = "major", color = "black", linewidth = 0.5)
        ax[1].grid(True, which = "major", color = "black", linewidth = 0.5)

    plt.savefig(f"../imagens/{titulo}.pdf")
