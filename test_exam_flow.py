#!/usr/bin/env python
"""
test_exam_flow.py - Prueba completa del flujo de exámenes RAG LIGHT
Valida tanto examen tradicional como adaptativo
"""

import requests
import json
import sys
from typing import Dict, Any

# URL base del servidor
BASE_URL = "http://localhost:5000"

# Colores para salida
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_header(text: str):
    """Imprime un encabezado"""
    print(f"\n{BLUE}{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}{RESET}\n")

def print_success(text: str):
    """Imprime un mensaje de éxito"""
    print(f"{GREEN}✓ {text}{RESET}")

def print_error(text: str):
    """Imprime un mensaje de error"""
    print(f"{RED}✗ {text}{RESET}")

def print_info(text: str):
    """Imprime información"""
    print(f"{YELLOW}ℹ {text}{RESET}")

def test_student_registration(name: str) -> bool:
    """Prueba el registro de un estudiante"""
    print_header(f"Registrando estudiante: {name}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/student/register",
            json={"name": name}
        )
        
        if response.status_code == 201:
            data = response.json()
            print_success(f"Estudiante registrado con ID: {data.get('student_id')}")
            return True
        else:
            print_error(f"Error al registrar: {response.status_code}")
            print(response.json())
            return False
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        return False

def test_traditional_exam(name: str) -> bool:
    """Prueba un examen tradicional completo"""
    print_header(f"Examen TRADICIONAL - {name}")
    
    try:
        # Paso 1: Iniciar examen
        print_info("1. Iniciando examen tradicional...")
        response = requests.post(
            f"{BASE_URL}/api/exam/start",
            json={
                "student_name": name,
                "exam_mode": "tradicional"
            }
        )
        
        if response.status_code != 200:
            print_error(f"Error al iniciar examen: {response.status_code}")
            print(response.json())
            return False
        
        exam_data = response.json()
        print_success(f"Examen iniciado")
        print(f"   Total preguntas: {exam_data.get('total_questions')}")
        print(f"   Pregunta 1: {exam_data.get('question')[:50]}...")
        
        # Guardar datos para pruebas
        first_question = {
            "id": exam_data.get("question_id"),
            "number": exam_data.get("question_number"),
            "text": exam_data.get("question"),
            "options": exam_data.get("options"),
            "correct": exam_data.get("correct_answer")
        }
        
        # Paso 2: Responder algunas preguntas
        print_info("2. Respondiendo preguntas...")
        
        # Pregunta 1 - Respuesta correcta
        answer1 = first_question["correct"]
        print(f"   Pregunta 1: Respondiendo '{answer1}' (correcto)")
        
        response = requests.post(
            f"{BASE_URL}/api/exam/answer",
            json={
                "student_name": name,
                "exam_mode": "tradicional",
                "question_id": first_question["id"],
                "question_number": first_question["number"],
                "answer": answer1,
                "question": first_question["text"],
                "correct_answer": first_question["correct"]
            }
        )
        
        if response.status_code != 200:
            print_error(f"Error al responder: {response.status_code}")
            print(response.json())
            return False
        
        answer_data = response.json()
        print_success(f"Respuesta procesada - Correcta: {answer_data.get('is_correct')}")
        
        # Prueba que hay siguiente pregunta
        if not answer_data.get("has_next"):
            print_info("No hay más preguntas después de la 1ª")
            return True
        
        # Pregunta 2 - Respuesta incorrecta
        second_question = {
            "id": answer_data.get("next_question_id"),
            "number": answer_data.get("next_question_number"),
            "text": answer_data.get("next_question"),
            "correct": answer_data.get("next_correct_answer")
        }
        
        print(f"   Pregunta 2: Respondiendo 'A' (posiblemente incorrecto)")
        
        response = requests.post(
            f"{BASE_URL}/api/exam/answer",
            json={
                "student_name": name,
                "exam_mode": "tradicional",
                "question_id": second_question["id"],
                "question_number": second_question["number"],
                "answer": "A",  # Respuesta aleatoria
                "question": second_question["text"],
                "correct_answer": second_question["correct"]
            }
        )
        
        if response.status_code != 200:
            print_error(f"Error al responder 2ª pregunta: {response.status_code}")
            print(response.json())
            return False
        
        answer_data = response.json()
        print_success(f"Respuesta 2 procesada - Correcta: {answer_data.get('is_correct')}")
        
        # Si hay más preguntas, mostrar info
        if answer_data.get("has_next"):
            print_info(f"Hay {answer_data.get('next_question_number')} preguntas pendientes")
        else:
            print_info("Examen completado")
        
        return True
        
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_adaptive_exam(name: str) -> bool:
    """Prueba un examen adaptativo"""
    print_header(f"Examen ADAPTATIVO - {name}")
    
    try:
        # Paso 1: Iniciar examen
        print_info("1. Iniciando examen adaptativo...")
        response = requests.post(
            f"{BASE_URL}/api/exam/start",
            json={
                "student_name": name,
                "exam_mode": "adaptativo"
            }
        )
        
        if response.status_code != 200:
            print_error(f"Error al iniciar examen: {response.status_code}")
            print(response.json())
            return False
        
        exam_data = response.json()
        print_success("Examen adaptativo iniciado")
        print(f"   Dificultad inicial: {exam_data.get('difficulty')}")
        print(f"   Pregunta 1: {exam_data.get('question')[:50]}...")
        
        # Guardar datos
        first_question = {
            "id": exam_data.get("question_id"),
            "number": exam_data.get("question_number"),
            "text": exam_data.get("question"),
            "options": exam_data.get("options"),
            "correct": exam_data.get("correct_answer")
        }
        
        # Paso 2: Responder preguntas
        print_info("2. Respondiendo preguntas adaptativas...")
        
        # Pregunta 1 - Correcta
        print(f"   Pregunta 1: Respondiendo correctamente")
        response = requests.post(
            f"{BASE_URL}/api/exam/answer",
            json={
                "student_name": name,
                "exam_mode": "adaptativo",
                "question_id": first_question["id"],
                "answer": first_question["correct"],
                "correct_answer": first_question["correct"]
            }
        )
        
        if response.status_code != 200:
            print_error(f"Error al responder: {response.status_code}")
            print(response.json())
            return False
        
        answer_data = response.json()
        print_success(f"Respuesta 1 procesada")
        print(f"   Correcta: {answer_data.get('is_correct')}")
        print(f"   Nueva dificultad: {answer_data.get('next_difficulty')}")
        
        # Pregunta 2
        if answer_data.get("next_question"):
            second_question = {
                "id": answer_data.get("next_question_id"),
                "number": answer_data.get("next_question_number", 2),
                "text": answer_data.get("next_question"),
                "correct": answer_data.get("next_correct_answer")
            }
            
            print(f"   Pregunta 2: Respondiendo incorrectamente")
            response = requests.post(
                f"{BASE_URL}/api/exam/answer",
                json={
                    "student_name": name,
                    "exam_mode": "adaptativo",
                    "question_id": second_question["id"],
                    "answer": "X",  # Respuesta claramente incorrecta
                    "correct_answer": second_question["correct"]
                }
            )
            
            if response.status_code != 200:
                print_error(f"Error al responder 2ª pregunta: {response.status_code}")
                print(response.json())
                return False
            
            answer_data = response.json()
            print_success(f"Respuesta 2 procesada")
            print(f"   Correcta: {answer_data.get('is_correct')}")
            print(f"   Nueva dificultad: {answer_data.get('next_difficulty')}")
        
        return True
        
    except Exception as e:
        print_error(f"Excepción: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Función principal de pruebas"""
    print(f"\n{BLUE}{'='*60}")
    print("  PRUEBA COMPLETA DEL SISTEMA RAG LIGHT")
    print("  Sistema de Aprendizaje Adaptativo - TFM")
    print(f"{'='*60}{RESET}\n")
    
    # Verificar que el servidor está disponible
    print_info("Verificando disponibilidad del servidor...")
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=2)
        if response.status_code == 200:
            print_success("Servidor disponible en http://localhost:5000")
        else:
            print_info("Servidor responde con estado 404 (normal si no hay endpoint /health)")
    except Exception as e:
        print_error(f"No se puede conectar al servidor: {str(e)}")
        print_error("Asegúrate de que el servidor Flask está corriendo")
        return
    
    # Prueba 1: Registro de estudiante para examen tradicional
    student1 = "Juan Estudiante Tradicional"
    if not test_student_registration(student1):
        print_error("No se pudo registrar el estudiante para examen tradicional")
        return
    
    # Prueba 2: Examen tradicional
    if not test_traditional_exam(student1):
        print_error("Error en el examen tradicional")
        return
    
    # Prueba 3: Registro de estudiante para examen adaptativo
    student2 = "María Estudiante Adaptativa"
    if not test_student_registration(student2):
        print_error("No se pudo registrar el estudiante para examen adaptativo")
        return
    
    # Prueba 4: Examen adaptativo
    if not test_adaptive_exam(student2):
        print_error("Error en el examen adaptativo")
        return
    
    # Resumen
    print_header("RESUMEN DE PRUEBAS")
    print_success("✓ Todas las pruebas completadas exitosamente")
    print(f"\n{BLUE}Endpoints validados:{RESET}")
    print("  1. POST /api/student/register - Registrar estudiante")
    print("  2. POST /api/exam/start - Iniciar examen (tradicional/adaptativo)")
    print("  3. POST /api/exam/answer - Procesar respuesta")
    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    main()
