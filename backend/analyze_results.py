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
        students_cols = (
            _get_table_columns(conn, "students") if "students" in tables else []
        )
        has_group_id = "group_id" in students_cols
        has_group_order = "group_order" in students_cols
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
        has_question_id = "question_id" in answers_cols
        has_answer_timestamp = "timestamp" in answers_cols

        join_questions = ""
        if "questions" in tables:
            if has_question_id:
                join_questions = "JOIN questions q ON q.id = a.question_id"
            else:
                join_questions = "JOIN questions q ON a.question_text = q.pregunta"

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

        # === 5.2 Resultados académicos por grupo (si hay group_id) ===
        if has_group_id:
            q_scores_by_group_mode = f"""
            SELECT s.group_id AS group_id,
                   e.exam_mode AS mode,
                   AVG(e.score) AS mean_score,
                   {_std_sql('e.score')} AS std_score,
                   MIN(e.score) AS min_score,
                   MAX(e.score) AS max_score,
                   COUNT(*) AS n_exams
            FROM exams e
            JOIN students s ON s.id = e.student_id
            GROUP BY s.group_id, e.exam_mode
            ORDER BY s.group_id, e.exam_mode;
            """
            results["tabla5_2_grupo_modo"] = pd.read_sql_query(
                q_scores_by_group_mode, conn
            )

            q_scores_by_group = f"""
            SELECT s.group_id AS group_id,
                   AVG(e.score) AS mean_score,
                   {_std_sql('e.score')} AS std_score,
                   MIN(e.score) AS min_score,
                   MAX(e.score) AS max_score,
                   COUNT(*) AS n_exams
            FROM exams e
            JOIN students s ON s.id = e.student_id
            GROUP BY s.group_id
            ORDER BY s.group_id;
            """
            results["tabla5_2_grupo"] = pd.read_sql_query(q_scores_by_group, conn)

            q_scores_by_student = """
            SELECT s.group_id AS group_id,
                   s.name AS student_name,
                   e.exam_mode AS mode,
                   e.score,
                   e.correct_answers,
                   e.total_questions,
                   e.exam_date
            FROM exams e
            JOIN students s ON s.id = e.student_id
            ORDER BY s.group_id, s.name, e.exam_date;
            """
            results["tabla5_2_alumnos"] = pd.read_sql_query(q_scores_by_student, conn)

        # Tabla 2b: nota media y desviación por modo y por tema (por respuesta)
        if topic_col and "questions" in tables and join_questions:
            q_scores_by_topic = f"""
            SELECT e.exam_mode AS mode,
                   q.{topic_col} AS topic,
                   AVG(a.is_correct * 100.0) AS mean_score,
                   {_std_sql('a.is_correct * 100.0')} AS std_score,
                   COUNT(*) AS n_answers
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            {join_questions}
            GROUP BY e.exam_mode, q.{topic_col}
            ORDER BY e.exam_mode, q.{topic_col};
            """
            results["tabla2_notas_tema"] = pd.read_sql_query(q_scores_by_topic, conn)
            results["tabla2_acierto_tema"] = results["tabla2_notas_tema"].rename(
                columns={"mean_score": "accuracy_pct", "std_score": "std_accuracy"}
            )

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

        # === 5.3 Proceso de evaluación por grupo ===
        if has_group_id:
            if has_attempt:
                q_attempts_group = """
                SELECT s.group_id AS group_id,
                       e.exam_mode AS mode,
                       AVG(a.attempt_number) AS mean_attempts,
                       COUNT(*) AS n_answers
                FROM answers a
                JOIN exams e ON e.id = a.exam_id
                JOIN students s ON s.id = e.student_id
                GROUP BY s.group_id, e.exam_mode
                ORDER BY s.group_id, e.exam_mode;
                """
                results["tabla5_3_intentos"] = pd.read_sql_query(
                    q_attempts_group, conn
                )

            if has_difficulty:
                q_difficulty_group = """
                SELECT s.group_id AS group_id,
                       e.exam_mode AS mode,
                       AVG(a.difficulty_level) AS mean_difficulty,
                       COUNT(*) AS n_answers
                FROM answers a
                JOIN exams e ON e.id = a.exam_id
                JOIN students s ON s.id = e.student_id
                WHERE a.difficulty_level IS NOT NULL
                GROUP BY s.group_id, e.exam_mode
                ORDER BY s.group_id, e.exam_mode;
                """
                results["tabla5_3_dificultad"] = pd.read_sql_query(
                    q_difficulty_group, conn
                )

            if has_answer_timestamp:
                q_duration_exam = """
                SELECT a.exam_id,
                       s.group_id AS group_id,
                       e.exam_mode AS mode,
                       (strftime('%s', MAX(a.timestamp)) - strftime('%s', MIN(a.timestamp))) AS duration_sec
                FROM answers a
                JOIN exams e ON e.id = a.exam_id
                JOIN students s ON s.id = e.student_id
                GROUP BY a.exam_id, s.group_id, e.exam_mode
                HAVING COUNT(*) > 1
                ORDER BY a.exam_id;
                """
                durations = pd.read_sql_query(q_duration_exam, conn)
                results["tabla5_3_duracion_examen"] = durations
                if not durations.empty:
                    results["tabla5_3_duracion_resumen"] = durations.groupby(
                        ["group_id", "mode"], as_index=False
                    ).agg(
                        mean_duration_sec=("duration_sec", "mean"),
                        std_duration_sec=("duration_sec", "std"),
                        n_exams=("exam_id", "count"),
                    ).fillna(0)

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

        # === 5.4 Uso de IA (solo adaptativo) ===
        if has_group_id and has_ai_used:
            q_ai_usage_group = """
            SELECT s.group_id AS group_id,
                   COUNT(DISTINCT e.id) AS n_exams,
                   SUM(a.ai_explanation_used) AS ai_interventions,
                   AVG(a.ai_explanation_used) AS ai_per_answer,
                   AVG(CASE WHEN a.ai_explanation_used = 1 THEN a.attempt_number ELSE NULL END)
                       AS mean_attempt_when_ai
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            JOIN students s ON s.id = e.student_id
            WHERE e.exam_mode = 'adaptativo'
            GROUP BY s.group_id
            ORDER BY s.group_id;
            """
            results["tabla5_4_ia_grupo"] = pd.read_sql_query(q_ai_usage_group, conn)

            q_ai_by_attempt = """
            SELECT s.group_id AS group_id,
                   a.attempt_number AS attempt_number,
                   COUNT(*) AS ai_count
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            JOIN students s ON s.id = e.student_id
            WHERE e.exam_mode = 'adaptativo'
              AND a.ai_explanation_used = 1
            GROUP BY s.group_id, a.attempt_number
            ORDER BY s.group_id, a.attempt_number;
            """
            results["tabla5_4_ia_momento"] = pd.read_sql_query(
                q_ai_by_attempt, conn
            )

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

        # Métricas por época y tema (JOIN por texto si no hay question_id)
        if "questions" in tables and join_questions:
            if not has_question_id:
                q_no_match = """
                SELECT
                    SUM(CASE WHEN q.id IS NULL THEN 1 ELSE 0 END) AS no_match_count,
                    COUNT(*) AS total_answers
                FROM answers a
                LEFT JOIN questions q ON a.question_text = q.pregunta;
                """
                results["tabla_nomatch_preguntas"] = pd.read_sql_query(q_no_match, conn)

            # Epoca por examen (inferida por mayoría de respuestas)
            q_exam_epoca_cte = f"""
            WITH exam_epoca AS (
                SELECT a.exam_id,
                       e.exam_mode,
                       q.epoca,
                       COUNT(*) AS cnt,
                       ROW_NUMBER() OVER (
                           PARTITION BY a.exam_id
                           ORDER BY COUNT(*) DESC
                       ) AS rn
                FROM answers a
                JOIN exams e ON e.id = a.exam_id
                {join_questions}
                GROUP BY a.exam_id, e.exam_mode, q.epoca
            )
            """

            # Tabla 1: promedio de nota por modo y epoca
            q_score_by_mode_epoca = f"""
            {q_exam_epoca_cte}
            SELECT ee.exam_mode AS mode,
                   ee.epoca AS epoca,
                   AVG(e.score) AS mean_score,
                   COUNT(*) AS n_exams
            FROM exams e
            JOIN exam_epoca ee ON ee.exam_id = e.id
            WHERE ee.rn = 1
            GROUP BY ee.exam_mode, ee.epoca
            ORDER BY ee.exam_mode, ee.epoca;
            """
            results["tabla_epoca_nota"] = pd.read_sql_query(
                q_score_by_mode_epoca, conn
            )

            # Tabla 2: tasa de acierto por modo y epoca
            q_accuracy_by_mode_epoca = f"""
            SELECT e.exam_mode AS mode,
                   q.epoca AS epoca,
                   AVG(a.is_correct) * 100.0 AS accuracy_pct,
                   COUNT(*) AS n_answers
            FROM answers a
            JOIN exams e ON e.id = a.exam_id
            {join_questions}
            GROUP BY e.exam_mode, q.epoca
            ORDER BY e.exam_mode, q.epoca;
            """
            results["tabla_epoca_acierto"] = pd.read_sql_query(
                q_accuracy_by_mode_epoca, conn
            )

            # Tabla 3: intentos promedio por epoca (proxy si no hay attempt_number)
            if has_attempt:
                q_attempts_by_epoca = f"""
                SELECT q.epoca AS epoca,
                       AVG(a.attempt_number) AS mean_attempts,
                       COUNT(*) AS n_answers
                FROM answers a
                {join_questions}
                GROUP BY q.epoca
                ORDER BY q.epoca;
                """
                results["tabla_epoca_intentos"] = pd.read_sql_query(
                    q_attempts_by_epoca, conn
                )
            else:
                q_proxy_attempts = f"""
                SELECT q.epoca AS epoca,
                       AVG(CASE WHEN a.is_correct = 1 THEN 1 ELSE 2 END)
                           AS mean_attempts_proxy,
                       COUNT(*) AS n_answers
                FROM answers a
                {join_questions}
                GROUP BY q.epoca
                ORDER BY q.epoca;
                """
                results["tabla_epoca_intentos_proxy"] = pd.read_sql_query(
                    q_proxy_attempts, conn
                )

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
        if "tabla5_2_grupo" in results:
            _plot_bar(
                results["tabla5_2_grupo"],
                "group_id",
                "mean_score",
                "Nota media por grupo",
                "Nota media",
                figs_dir / "nota_media_por_grupo.png",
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
        if "tabla5_3_intentos" in results:
            _plot_bar(
                results["tabla5_3_intentos"],
                "group_id",
                "mean_attempts",
                "Intentos medios por grupo",
                "Intentos medios",
                figs_dir / "intentos_medios_por_grupo.png",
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
        if "tabla5_4_ia_grupo" in results:
            _plot_bar(
                results["tabla5_4_ia_grupo"],
                "group_id",
                "ai_interventions",
                "Intervenciones IA por grupo (adaptativo)",
                "Intervenciones IA",
                figs_dir / "ia_intervenciones_por_grupo.png",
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
