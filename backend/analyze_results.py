#!/usr/bin/env python
"""
Analiza resultados del TFM usando la base SQLite.
Genera métricas comparativas, tablas CSV/Excel y gráficos PNG.
"""

from __future__ import annotations

import argparse
import os
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import pandas as pd


def _find_default_db() -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    candidate = repo_root / "data" / "tfm_learning.db"
    return candidate


def _get_table_columns(conn: sqlite3.Connection, table: str) -> List[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return [r[1] for r in rows]


def _std_sql(expr: str) -> str:
    # Desviación estándar poblacional aproximada en SQLite
    return f"""
    CASE
        WHEN COUNT(1) > 1 THEN
            sqrt(AVG(({expr}) * ({expr})) - AVG({expr}) * AVG({expr}))
        ELSE 0
    END
    """


def _ensure_dirs(base: Path) -> Tuple[Path, Path]:
    tables_dir = base / "tablas"
    figs_dir = base / "figuras"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figs_dir.mkdir(parents=True, exist_ok=True)
    return tables_dir, figs_dir


def _save_table(
    df: pd.DataFrame,
    tables_dir: Path,
    excel_writer: pd.ExcelWriter,
    csv_name: str,
    sheet_name: str,
) -> None:
    csv_path = tables_dir / csv_name
    df.to_csv(csv_path, index=False)
    df.to_excel(excel_writer, sheet_name=sheet_name, index=False)


def _plot_bar(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    ylabel: str,
    out_path: Path,
) -> None:
    if df.empty:
        return
    plt.figure(figsize=(6, 4))
    plt.bar(df[x_col], df[y_col], color="#4a90e2")
    plt.title(title)
    plt.ylabel(ylabel)
    plt.xlabel("Modo")
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Analiza resultados del TFM (SQLite)")
    parser.add_argument(
        "--db",
        type=str,
        default=None,
        help="Ruta a la base SQLite (por defecto data/tfm_learning.db)",
    )
    parser.add_argument(
        "--reports",
        type=str,
        default=None,
        help="Carpeta base de salida (por defecto /reports en el repo)",
    )
    args = parser.parse_args()

    db_path = Path(args.db) if args.db else _find_default_db()
    if not db_path.exists():
        raise FileNotFoundError(f"No se encontró la BD en {db_path}")

    repo_root = Path(__file__).resolve().parents[1]
    reports_root = Path(args.reports) if args.reports else repo_root / "reports"
    tables_dir, figs_dir = _ensure_dirs(reports_root)

    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row

        tables = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        if "exams" not in tables or "answers" not in tables:
            raise RuntimeError("La BD no contiene las tablas mínimas (exams, answers).")

        answers_cols = _get_table_columns(conn, "answers")
        questions_cols = (
            _get_table_columns(conn, "questions") if "questions" in tables else []
        )
        topic_col = None
        if "tema" in questions_cols:
            topic_col = "tema"
        elif "topic" in questions_cols:
            topic_col = "topic"

        has_ai_used = "ai_explanation_used" in answers_cols
        has_attempt = "attempt_number" in answers_cols
        has_difficulty = "difficulty_level" in answers_cols

        results: Dict[str, pd.DataFrame] = {}

        # Tabla 1: número de exámenes por modo
        q_exams_by_mode = """
        SELECT exam_mode AS mode,
               COUNT(*) AS exam_count
        FROM exams
        GROUP BY exam_mode
        ORDER BY exam_mode;
        """
        results["tabla1_grupos"] = pd.read_sql_query(q_exams_by_mode, conn)

        # Tabla 2: nota media y desviación por modo (usa score del examen)
        q_scores_by_mode = f"""
        SELECT exam_mode AS mode,
               AVG(score) AS mean_score,
               {_std_sql('score')} AS std_score,
               COUNT(*) AS n_exams
        FROM exams
        GROUP BY exam_mode
        ORDER BY exam_mode;
        """
        results["tabla2_notas"] = pd.read_sql_query(q_scores_by_mode, conn)

        # Tabla 2b: nota media y desviación por modo y por tema (por respuesta)
        if topic_col and "questions" in tables:
            q_scores_by_topic = f"""
            SELECT e.exam_mode AS mode,
                   q.{topic_col} AS topic,
                   AVG(a.is_correct * 100.0) AS mean_score,
                   {_std_sql('a.is_correct * 100.0')} AS std_score,
                   COUNT(*) AS n_answers
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            JOIN questions q ON q.id = a.question_id
            GROUP BY e.exam_mode, q.{topic_col}
            ORDER BY e.exam_mode, q.{topic_col};
            """
            results["tabla2_notas_tema"] = pd.read_sql_query(q_scores_by_topic, conn)

        # Tabla 3: intentos medios por respuesta (por modo) + % IA usada
        if has_attempt:
            q_attempts = """
            SELECT e.exam_mode AS mode,
                   AVG(a.attempt_number) AS mean_attempts,
                   COUNT(*) AS n_answers
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            GROUP BY e.exam_mode
            ORDER BY e.exam_mode;
            """
            attempts_df = pd.read_sql_query(q_attempts, conn)
        else:
            attempts_df = pd.DataFrame(columns=["mode", "mean_attempts", "n_answers"])

        if has_ai_used:
            q_ai_used = """
            SELECT e.exam_mode AS mode,
                   AVG(a.ai_explanation_used) * 100.0 AS pct_ai_used,
                   SUM(a.ai_explanation_used) AS ai_used_count,
                   COUNT(*) AS n_answers
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            GROUP BY e.exam_mode
            ORDER BY e.exam_mode;
            """
            ai_used_df = pd.read_sql_query(q_ai_used, conn)
        else:
            ai_used_df = pd.DataFrame(
                columns=["mode", "pct_ai_used", "ai_used_count", "n_answers"]
            )

        if not attempts_df.empty or not ai_used_df.empty:
            results["tabla3_proceso"] = attempts_df.merge(
                ai_used_df, on="mode", how="outer"
            )

        # Tabla tokens: media y total de tokens_used por modo + total
        if "ai_feedback" in tables:
            q_tokens_by_mode = """
            SELECT e.exam_mode AS mode,
                   COUNT(*) AS ai_feedback_count,
                   AVG(f.tokens_used) AS mean_tokens,
                   SUM(f.tokens_used) AS total_tokens
            FROM ai_feedback f
            JOIN answers a ON a.id = f.answer_id
            JOIN exams e ON e.id = a.exam_id
            GROUP BY e.exam_mode
            ORDER BY e.exam_mode;
            """
            tokens_df = pd.read_sql_query(q_tokens_by_mode, conn)
            totals = pd.DataFrame(
                [
                    {
                        "mode": "total",
                        "ai_feedback_count": tokens_df["ai_feedback_count"].sum(),
                        "mean_tokens": (
                            tokens_df["mean_tokens"].mean()
                            if not tokens_df.empty
                            else 0
                        ),
                        "total_tokens": tokens_df["total_tokens"].sum(),
                    }
                ]
            )
            results["tabla_tokens"] = pd.concat([tokens_df, totals], ignore_index=True)

        # Dificultad: promedio por examen y resumen por modo
        if has_difficulty:
            q_difficulty_exam = """
            SELECT a.exam_id,
                   e.exam_mode AS mode,
                   AVG(a.difficulty_level) AS avg_difficulty,
                   COUNT(*) AS n_answers
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            WHERE a.difficulty_level IS NOT NULL
            GROUP BY a.exam_id, e.exam_mode
            ORDER BY a.exam_id;
            """
            diff_exam_df = pd.read_sql_query(q_difficulty_exam, conn)
            results["tabla_dificultad_examen"] = diff_exam_df

            if not diff_exam_df.empty:
                summary = diff_exam_df.groupby("mode", as_index=False).agg(
                    mean_avg_difficulty=("avg_difficulty", "mean"),
                    std_avg_difficulty=("avg_difficulty", "std"),
                    n_exams=("exam_id", "count"),
                )
                summary["std_avg_difficulty"] = summary["std_avg_difficulty"].fillna(0)
                results["tabla_dificultad_resumen"] = summary

            # Delta de dificultad entre preguntas consecutivas
            q_difficulty_series = """
            SELECT a.exam_id,
                   e.exam_mode AS mode,
                   a.question_number,
                   a.difficulty_level
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            WHERE a.difficulty_level IS NOT NULL
            ORDER BY a.exam_id, a.question_number;
            """
            diff_series = pd.read_sql_query(q_difficulty_series, conn)
            if not diff_series.empty:
                deltas = []
                for exam_id, group in diff_series.groupby("exam_id"):
                    group = group.sort_values("question_number")
                    delta_vals = group["difficulty_level"].diff().dropna()
                    deltas.append(
                        {
                            "exam_id": exam_id,
                            "mode": group["mode"].iloc[0],
                            "avg_delta_difficulty": (
                                delta_vals.mean() if not delta_vals.empty else 0
                            ),
                            "n_deltas": len(delta_vals),
                        }
                    )
                delta_df = pd.DataFrame(deltas)
                results["tabla_dificultad_delta_examen"] = delta_df

                if not delta_df.empty:
                    delta_summary = delta_df.groupby("mode", as_index=False).agg(
                        mean_delta_difficulty=("avg_delta_difficulty", "mean"),
                        std_delta_difficulty=("avg_delta_difficulty", "std"),
                        n_exams=("exam_id", "count"),
                    )
                    delta_summary["std_delta_difficulty"] = delta_summary[
                        "std_delta_difficulty"
                    ].fillna(0)
                    results["tabla_dificultad_delta_resumen"] = delta_summary

        # Exportar CSV y Excel
        excel_path = reports_root / "resultados_tfm.xlsx"
        with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
            for key, df in results.items():
                csv_name = f"{key}.csv"
                sheet = key[:31]
                _save_table(df, tables_dir, writer, csv_name, sheet)

        # Gráficos solicitados
        if "tabla2_notas" in results:
            _plot_bar(
                results["tabla2_notas"],
                "mode",
                "mean_score",
                "Nota media por modo",
                "Nota media",
                figs_dir / "nota_media_por_modo.png",
            )
        if (
            "tabla3_proceso" in results
            and "mean_attempts" in results["tabla3_proceso"].columns
        ):
            _plot_bar(
                results["tabla3_proceso"].dropna(subset=["mean_attempts"]),
                "mode",
                "mean_attempts",
                "Intentos medios por modo",
                "Intentos medios",
                figs_dir / "intentos_medios_por_modo.png",
            )
        if (
            "tabla3_proceso" in results
            and "pct_ai_used" in results["tabla3_proceso"].columns
        ):
            _plot_bar(
                results["tabla3_proceso"].dropna(subset=["pct_ai_used"]),
                "mode",
                "pct_ai_used",
                "% IA usada por modo",
                "% IA usada",
                figs_dir / "porcentaje_ia_usada_por_modo.png",
            )
        if "tabla_tokens" in results:
            tokens_plot_df = results["tabla_tokens"].query("mode != 'total'").copy()
            _plot_bar(
                tokens_plot_df,
                "mode",
                "mean_tokens",
                "Media de tokens por modo",
                "Tokens medios",
                figs_dir / "tokens_medios_por_modo.png",
            )

        print(f"✅ Reportes generados en: {reports_root}")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
