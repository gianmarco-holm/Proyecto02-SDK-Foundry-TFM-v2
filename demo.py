"""
demo.py - Script de demostración del sistema TFM
Crea estudiantes de prueba y ejecuta exámenes de demostración
"""

import json
import requests
from datetime import datetime
from time import sleep
from pathlib import Path

# Configuración
API_BASE = "http://localhost:5000/api"
DEMO_STUDENTS = [
    "Ana García",
    "Carlos López",
    "María Rodríguez",
    "Juan Pérez",
    "Sofia Martínez",
]


def demo_traditional_exam(student_name):
    """Ejecuta un examen tradicional de demostración"""
    print(f"\n📘 EXAMEN TRADICIONAL - {student_name}")
    print("-" * 60)

    try:
        # Registrar estudiante
        resp = requests.post(
            f"{API_BASE}/student/register", json={"name": student_name}
        )
        if resp.status_code != 201:
            print(f"❌ Error registrando estudiante: {resp.json()}")
            return False

        print(f"✓ Estudiante registrado: {student_name}")

        # Iniciar examen
        resp = requests.post(
            f"{API_BASE}/exam/start",
            json={"student_name": student_name, "exam_mode": "tradicional"},
        )
        if resp.status_code != 200:
            print(f"❌ Error iniciando examen: {resp.json()}")
            return False

        data = resp.json()
        total_questions = data["total_questions"]
        correct_count = 0
        responses = []

        print(f"✓ Examen iniciado: {total_questions} preguntas")
        print(f"  Pregunta 1: {data['question'][:50]}...")

        # Simular respuestas (alternando correctas e incorrectas)
        for i in range(1, total_questions + 1):
            # Responder A por defecto (simulación)
            answer = "A"
            is_correct = i % 2 == 0  # Alternar correcto/incorrecto

            resp = requests.post(
                f"{API_BASE}/exam/answer",
                json={
                    "student_name": student_name,
                    "exam_mode": "tradicional",
                    "question_number": i,
                    "answer": answer,
                },
            )

            if resp.status_code == 200:
                answer_data = resp.json()
                if answer_data["is_correct"]:
                    correct_count += 1
                    print(f"  Pregunta {i}: ✓ Correcta")
                else:
                    print(f"  Pregunta {i}: ✗ Incorrecta")

                responses.append(answer_data)

            sleep(0.5)  # Pequeña pausa

        # Finalizar examen
        resp = requests.post(
            f"{API_BASE}/exam/finish",
            json={
                "student_name": student_name,
                "exam_mode": "tradicional",
                "total_questions": total_questions,
                "correct_answers": correct_count,
                "responses": responses,
            },
        )

        if resp.status_code == 200:
            result = resp.json()
            print(f"\n✓ Examen finalizado")
            print(f"  Puntuación: {result['score']}%")
            print(f"  Respuestas correctas: {correct_count}/{total_questions}")
            print(f"  {result['assessment']}")
            return True
        else:
            print(f"❌ Error finalizando examen: {resp.json()}")
            return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def demo_adaptive_exam(student_name):
    """Ejecuta un examen adaptativo de demostración"""
    print(f"\n🤖 EXAMEN ADAPTATIVO - {student_name}")
    print("-" * 60)

    try:
        # Registrar estudiante
        resp = requests.post(
            f"{API_BASE}/student/register", json={"name": student_name}
        )
        if resp.status_code != 201:
            print(f"❌ Error registrando estudiante: {resp.json()}")
            return False

        print(f"✓ Estudiante registrado: {student_name}")

        # Iniciar examen
        resp = requests.post(
            f"{API_BASE}/exam/start",
            json={"student_name": student_name, "exam_mode": "adaptativo"},
        )
        if resp.status_code != 200:
            print(f"❌ Error iniciando examen: {resp.json()}")
            return False

        data = resp.json()
        print(f"✓ Examen adaptativo iniciado")
        print(f"  Dificultad inicial: {data.get('difficulty', 2)}")

        # Simular 5 preguntas adaptativas
        correct_count = 0
        responses = []

        for i in range(1, 6):
            print(f"  Pregunta {i}: {data['question'][:50]}...")

            # Simular respuestas variadas
            answer = chr(65 + (i % 4))  # A, B, C, D alternando

            resp = requests.post(
                f"{API_BASE}/exam/answer",
                json={
                    "student_name": student_name,
                    "exam_mode": "adaptativo",
                    "question_number": i,
                    "answer": answer,
                },
            )

            if resp.status_code == 200:
                answer_data = resp.json()
                if answer_data["is_correct"]:
                    correct_count += 1
                    print(
                        f"         ✓ Correcta | Difícultad: {answer_data.get('next_difficulty', '?')}"
                    )
                else:
                    print(f"         ✗ Incorrecta")

                # Preparar siguiente pregunta
                data = {
                    "question": answer_data.get("next_question", ""),
                    "options": answer_data.get("next_options", {}),
                    "difficulty": answer_data.get("next_difficulty", 2),
                }
                responses.append(answer_data)

            sleep(0.5)

        # Finalizar examen
        resp = requests.post(
            f"{API_BASE}/exam/finish",
            json={
                "student_name": student_name,
                "exam_mode": "adaptativo",
                "total_questions": 5,
                "correct_answers": correct_count,
                "responses": responses,
            },
        )

        if resp.status_code == 200:
            result = resp.json()
            print(f"\n✓ Examen adaptativo finalizado")
            print(f"  Puntuación: {result['score']}%")
            print(f"  Respuestas correctas: {correct_count}/5")
            print(f"  {result['assessment']}")
            return True
        else:
            print(f"❌ Error finalizando examen: {resp.json()}")
            return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def get_statistics():
    """Obtiene y muestra estadísticas del sistema"""
    print("\n📊 ESTADÍSTICAS DEL SISTEMA")
    print("-" * 60)

    try:
        resp = requests.get(f"{API_BASE}/statistics")
        if resp.status_code == 200:
            stats = resp.json()["statistics"]
            print(f"✓ Estudiantes registrados: {stats['total_students']}")
            print(f"✓ Exámenes realizados: {stats['total_exams']}")
            print(f"✓ Puntuación promedio: {stats['average_score']}%")
            print(f"✓ Exámenes por modo: {stats['exams_by_mode']}")
        else:
            print(f"❌ Error obteniendo estadísticas")
    except Exception as e:
        print(f"❌ Error: {e}")


def get_student_results(name):
    """Obtiene resultados de un estudiante"""
    print(f"\n👤 RESULTADOS DE {name}")
    print("-" * 60)

    try:
        resp = requests.get(f"{API_BASE}/student/{name}/results")
        if resp.status_code == 200:
            data = resp.json()["student"]
            print(f"✓ Estudiante: {data['name']}")
            print(f"✓ Exámenes realizados: {len(data['exams'])}")

            if data["exams"]:
                for exam in data["exams"]:
                    print(f"\n  - Modo: {exam['exam_mode']}")
                    print(f"    Puntuación: {exam['score']}%")
                    print(
                        f"    Respuestas correctas: {exam['correct_answers']}/{exam['total_questions']}"
                    )
                    print(f"    Fecha: {exam['exam_date']}")
        else:
            print(f"❌ Estudiante no encontrado")
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Ejecuta la demostración"""
    print("=" * 60)
    print("🎓 DEMOSTRACIÓN - Sistema de Aprendizaje Adaptativo")
    print("=" * 60)
    print("Historia del Perú - Educación Inclusiva")
    print()

    # Verificar que el servidor esté disponible
    try:
        resp = requests.get(f"{API_BASE.replace('/api', '')}/health")
        if resp.status_code != 200:
            print("⚠️  ¿El servidor está corriendo?")
            print("Ejecuta: python backend/app.py")
            return
    except:
        print("❌ No se puede conectar al servidor")
        print("Asegúrate de que está corriendo en http://localhost:5000")
        print("Ejecuta: python backend/app.py")
        return

    print("✓ Servidor disponible en http://localhost:5000\n")

    # Ejecutar demostraciones
    print("🔍 Ejecutando demostraciones...\n")

    # Demo tradicional
    if demo_traditional_exam(DEMO_STUDENTS[0]):
        print("✓ Examen tradicional completado")

    # Demo adaptativo
    if demo_adaptive_exam(DEMO_STUDENTS[1]):
        print("✓ Examen adaptativo completado")

    # Mostrar estadísticas
    get_statistics()

    # Mostrar resultados
    get_student_results(DEMO_STUDENTS[0])
    get_student_results(DEMO_STUDENTS[1])

    print("\n" + "=" * 60)
    print("✅ Demostración completada exitosamente")
    print("=" * 60)


if __name__ == "__main__":
    main()
