#usar pandas para generar un dataframe con el csv
#usar esos datos para hacer visualizaciones con matplotlib o seaborn
#ejemplo: grafico de barras con los generos mas comunes, o un wordcloud
#calcular metricas a partir del one hot encoding de la descripcion
import argparse
import logging
import os

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from Estructura import LOG_LEVEL


# --- Carga -----------------------------------------------------------------

def cargar_df(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    bool_cols = [c for c in df.columns if c.startswith("kw_")]
    for c in bool_cols:
        df[c] = df[c].astype(int)
    df["descripcion"] = df["descripcion"].fillna("")
    df["genero"] = df["genero"].fillna("(sin genero)")
    df["autor"] = df["autor"].fillna("(desconocido)")
    return df


def _kw_cols(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c.startswith("kw_")]


def _label(col: str) -> str:
    return col.removeprefix("kw_").replace("_", " ")


# --- Visualizaciones -------------------------------------------------------

def grafico_generos(df: pd.DataFrame, salida: str, top: int = 15) -> None:
    serie = df["genero"].value_counts().head(top)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(x=serie.values, y=serie.index, ax=ax, palette="viridis", hue=serie.index, legend=False)
    ax.set_title(f"Top {top} géneros")
    ax.set_xlabel("Cantidad de juegos")
    ax.set_ylabel("Género")
    fig.tight_layout()
    fig.savefig(os.path.join(salida, "generos.png"), dpi=120)
    plt.close(fig)


def grafico_keywords(df: pd.DataFrame, salida: str, top: int = 20) -> None:
    cols = _kw_cols(df)
    if not cols:
        return
    totales = df[cols].sum().sort_values(ascending=False).head(top)
    etiquetas = [_label(c) for c in totales.index]
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.barplot(x=totales.values, y=etiquetas, ax=ax, palette="rocket", hue=etiquetas, legend=False)
    ax.set_title(f"Top {top} keywords presentes en las descripciones")
    ax.set_xlabel("Cantidad de juegos que la mencionan")
    ax.set_ylabel("Keyword")
    fig.tight_layout()
    fig.savefig(os.path.join(salida, "keywords.png"), dpi=120)
    plt.close(fig)


def grafico_correlacion(df: pd.DataFrame, salida: str, top: int = 15) -> None:
    cols = _kw_cols(df)
    if len(cols) < 2:
        return
    totales = df[cols].sum().sort_values(ascending=False).head(top)
    sub = df[totales.index].rename(columns={c: _label(c) for c in totales.index})
    corr = sub.corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax, cbar_kws={"shrink": 0.8})
    ax.set_title(f"Correlación entre las top {top} keywords")
    fig.tight_layout()
    fig.savefig(os.path.join(salida, "correlacion_keywords.png"), dpi=120)
    plt.close(fig)


def grafico_keywords_por_juego(df: pd.DataFrame, salida: str) -> None:
    cols = _kw_cols(df)
    if not cols:
        return
    conteo = df[cols].sum(axis=1)
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.histplot(x=conteo.to_numpy(), bins=range(0, int(conteo.max()) + 2), ax=ax, color="#3a7ca5")
    ax.set_title("Distribución de cantidad de keywords por juego")
    ax.set_xlabel("Keywords detectadas en la descripción")
    ax.set_ylabel("Juegos")
    fig.tight_layout()
    fig.savefig(os.path.join(salida, "keywords_por_juego.png"), dpi=120)
    plt.close(fig)


def grafico_top_autores(df: pd.DataFrame, salida: str, top: int = 15) -> None:
    serie = df["autor"].value_counts().head(top)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(x=serie.values, y=serie.index, ax=ax, palette="mako", hue=serie.index, legend=False)
    ax.set_title(f"Top {top} autores con más juegos publicados")
    ax.set_xlabel("Cantidad de juegos")
    ax.set_ylabel("Autor")
    fig.tight_layout()
    fig.savefig(os.path.join(salida, "autores.png"), dpi=120)
    plt.close(fig)


# --- Métricas --------------------------------------------------------------

def imprimir_metricas(df: pd.DataFrame, log: logging.Logger) -> None:
    log.info("Total de juegos: %d", len(df))
    log.info("Géneros únicos: %d", df["genero"].nunique())
    log.info("Autores únicos: %d", df["autor"].nunique())

    cols = _kw_cols(df)
    if cols:
        totales = df[cols].sum().sort_values(ascending=False)
        log.info("Keyword más frecuente: %s (%d juegos)", _label(totales.index[0]), int(totales.iloc[0]))
        log.info("Keywords promedio por juego: %.2f", df[cols].sum(axis=1).mean())
        sin_keywords = int((df[cols].sum(axis=1) == 0).sum())
        log.info("Juegos sin ninguna keyword detectada: %d (%.1f%%)",
                 sin_keywords, 100 * sin_keywords / len(df))


# --- Main ------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Visualizaciones del CSV de juegos roguelike.")
    parser.add_argument("--csv", default="roguelike.csv")
    parser.add_argument("--salida", default="graficos")
    parser.add_argument("--top", type=int, default=15)
    args = parser.parse_args()

    logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    log = logging.getLogger("graphics")

    if not os.path.exists(args.csv):
        log.error("No existe %s. Generalo primero con: python CsvScript.py", args.csv)
        return 1

    os.makedirs(args.salida, exist_ok=True)
    sns.set_theme(style="whitegrid")

    df = cargar_df(args.csv)
    imprimir_metricas(df, log)

    grafico_generos(df, args.salida, top=args.top)
    grafico_keywords(df, args.salida, top=max(args.top, 20))
    grafico_correlacion(df, args.salida, top=args.top)
    grafico_keywords_por_juego(df, args.salida)
    grafico_top_autores(df, args.salida, top=args.top)

    log.info("Gráficos guardados en %s/", args.salida)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
