#!/usr/bin/env python
"""
test_simple.py - Prueba simple del sistema RAG LIGHT
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

# Esperar a que el servidor esté listo
print("Esperando a que el servidor esté listo...")
time.sleep(2)

try:
    print("\n1. Registrando estudiante...")
    response = requests.post(
        f"{BASE_URL}/api/student/register",
        json={"name": "Test Student 1"},
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
    
    print("\n2. Iniciando examen tradicional...")
    response = requests.post(
        f"{BASE_URL}/api/exam/start",
        json={
            "student_name": "Test Student 1",
            "exam_mode": "tradicional"
        },
        timeout=5
    )
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Response: {json.dumps(data, ensure_ascii=False, indent=2)}")
    
    if response.status_code == 200:
        print("\n3. Respondiendo primera pregunta...")
        response = requests.post(
            f"{BASE_URL}/api/exam/answer",
            json={
                "student_name": "Test Student 1",
                "exam_mode": "tradicional",
                "question_id": data.get("question_id"),
                "question_number": data.get("question_number"),
                "answer": data.get("correct_answer"),
                "question": data.get("question"),
                "correct_answer": data.get("correct_answer")
            },
            timeout=5
        )
        print(f"   Status: {response.status_code}")
        answer_data = response.json()
        print(f"   Correcta: {answer_data.get('is_correct')}")
        print(f"   Siguiente pregunta: {answer_data.get('has_next')}")
        
        if answer_data.get('next_question'):
            print(f"   Pregunta 2: {answer_data.get('next_question')[:50]}...")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
