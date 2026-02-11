/**
 * app.js - Lógica del Frontend
 * Sistema de Aprendizaje Adaptativo - Historia del Perú
 * 
 * CARACTERÍSTICAS:
 * - Selección de Avatar para personalización
 * - Preferencia de Aprendizaje (detallado, ejemplos, breve)
 * - Sistema de Niveles (Yachapakun → Aucacuna → Sinchi → Apu → Apuquispay)
 * - Feedback adaptativo según perfil del estudiante
 */

// ============================================
// CONFIGURACIÓN
// ============================================

const CONFIG = {
    API_URL: 'http://localhost:5000/api',
    QUESTION_TIME_LIMIT: 60000, // 60 segundos
    DEFAULT_TOTAL_QUESTIONS: 10,
    MAX_QUESTIONS_TRADITIONAL: 10,
    SLOW_PACE_DELAY: 1000 // Milisegundos adicionales en modo ritmo pausado
};

// ============================================
// SISTEMA DE NIVELES - Configuración
// ============================================

const LEVEL_SYSTEM = {
    1: { name: 'Yachapakun (Aprendiz)', icon: '🪶', minPercent: 0, color: '#4CAF50', desc: 'Estás empezando a conocer las crónicas.' },
    2: { name: 'Aucacuna (Guerrero)', icon: '⚔️', minPercent: 20, color: '#7CB342', desc: 'Ya dominas los conceptos básicos de la historia.' },
    3: { name: 'Sinchi (Caudillo)', icon: '🛡️', minPercent: 40, color: '#FF9800', desc: 'Eres un experto en batallas y fechas clave.' },
    4: { name: 'Apu (Señor de la Región)', icon: '🏔️', minPercent: 60, color: '#FF7043', desc: 'Tu conocimiento abarca todo un \"Suyo\" (región).' },
    5: { name: 'Apuquispay (General del Imperio)', icon: '🦅', minPercent: 80, color: '#9C27B0', desc: 'Has conquistado la historia del Perú.' }
};

// ============================================
// AVATARES DISPONIBLES
// ============================================

const AVATARS = {
    '🦜': { name: 'Loro Sabio', trait: 'curioso', encouragement: '¡Sigue explorando!' },
    '🐆': { name: 'Jaguar Veloz', trait: 'decidido', encouragement: '¡Adelante, campeón!' },
    '🐢': { name: 'Tortuga Sabia', trait: 'paciente', encouragement: '¡Paso a paso lo lograrás!' },
    '🐒': { name: 'Mono Aventurero', trait: 'juguetón', encouragement: '¡Qué divertido aprender!' },
    '🦙': { name: 'Llama Andina', trait: 'noble', encouragement: '¡Eres muy valiente!' },
    '🦅': { name: 'Cóndor Majestuoso', trait: 'observador', encouragement: '¡Tienes gran visión!' }
};

// ============================================
// ESTADO GLOBAL - Extendido con perfil
// ============================================

const appState = {
    // Datos del estudiante
    studentName: '',
    epoca: '',
    
    // Perfil de personalización (NUEVO)
    avatar: '',
    avatarName: '',
    learningStyle: '', // 'detailed', 'examples', 'brief'
    
    // Sistema de niveles (NUEVO)
    currentLevel: 1,
    highestLevel: 1, // Nivel actual según porcentaje
    
    // Estado del examen
    examMode: 'tradicional',
    currentQuestion: 1,
    totalQuestions: CONFIG.DEFAULT_TOTAL_QUESTIONS,
    correctAnswers: 0,
    responses: [],
    examInProgress: false,
    currentQuestionId: null,
    currentQuestionCorrectAnswer: null,
    examId: null,
    nextQuestionData: null,
    currentAttempt: 1,
    
    // Accesibilidad
    accessibility: {
        textToSpeech: false,
        dyslexiaFont: false,
        highContrast: false,
        slowPace: false,
        largerText: false
    }
};

// ============================================
// ELEMENTOS DEL DOM
// ============================================

const elements = {
    // Pantallas
    welcomeScreen: document.getElementById('welcomeScreen'),
    modeScreen: document.getElementById('modeScreen'),
    profileScreen: document.getElementById('profileScreen'),
    examScreen: document.getElementById('examScreen'),
    resultsScreen: document.getElementById('resultsScreen'),
    detailsScreen: document.getElementById('detailsScreen'),
    errorScreen: document.getElementById('errorScreen'),

    // Welcome
    studentNameInput: document.getElementById('studentName'),
    periodGrid: document.getElementById('periodGrid'),
    continueBtn: document.getElementById('continueBtn'),

    // Mode
    traditionalCard: document.getElementById('traditionalCard'),
    adaptiveCard: document.getElementById('adaptiveCard'),
    backToWelcome: document.getElementById('backToWelcome'),

    // Profile (NUEVO)
    profileScreen: document.getElementById('profileScreen'),
    avatarGrid: document.getElementById('avatarGrid'),
    learningStyleGrid: document.getElementById('learningStyleGrid'),
    backToMode: document.getElementById('backToMode'),
    startExamBtn: document.getElementById('startExamBtn'),
    profileSummary: document.getElementById('profileSummary'),
    summaryAvatar: document.getElementById('summaryAvatar'),
    summaryStyle: document.getElementById('summaryStyle'),

    // Exam
    studentAvatar: document.getElementById('studentAvatar'),
    studentNameDisplay: document.getElementById('studentNameDisplay'),
    examModeDisplay: document.getElementById('examModeDisplay'),
    levelDisplay: document.getElementById('levelDisplay'),
    levelBadge: document.getElementById('levelBadge'),
    levelText: document.getElementById('levelText'),
    questionText: document.getElementById('questionText'),
    optionALabel: document.getElementById('optionALabel'),
    optionBLabel: document.getElementById('optionBLabel'),
    optionCLabel: document.getElementById('optionCLabel'),
    optionDLabel: document.getElementById('optionDLabel'),
    submitBtn: document.getElementById('submitBtn'),
    feedbackArea: document.getElementById('feedbackArea'),
    feedbackText: document.getElementById('feedbackText'),
    nextBtn: document.getElementById('nextBtn'),
    cancelExamBtn: document.getElementById('cancelExamBtn'),
    progressFill: document.getElementById('progressFill'),
    progressText: document.getElementById('progressText'),
    progressMotivation: document.getElementById('progressMotivation'),

    // Results
    resultAvatar: document.getElementById('resultAvatar'),
    resultLevelBadge: document.getElementById('resultLevelBadge'),
    resultLevelIcon: document.getElementById('resultLevelIcon'),
    resultLevelName: document.getElementById('resultLevelName'),
    resultStudentName: document.getElementById('resultStudentName'),
    resultExamMode: document.getElementById('resultExamMode'),
    resultScore: document.getElementById('resultScore'),
    resultCorrectAnswers: document.getElementById('resultCorrectAnswers'),
    resultAssessment: document.getElementById('resultAssessment'),
    resultDate: document.getElementById('resultDate'),
    restartBtn: document.getElementById('restartBtn'),
    viewDetailsBtn: document.getElementById('viewDetailsBtn'),
    aiFeedbackBox: document.getElementById('aiFeedbackBox'),
    aiFeedbackText: document.getElementById('aiFeedbackText'),
    aiFeedbackSource: document.getElementById('aiFeedbackSource'),
    resultsProfile: document.querySelector('.results-profile'),

    // Details
    detailsList: document.getElementById('detailsList'),
    backToResults: document.getElementById('backToResults'),

    // Error
    errorMessage: document.getElementById('errorMessage'),
    errorRetry: document.getElementById('errorRetry'),
    errorHome: document.getElementById('errorHome'),

    // Accessibility
    accessibilityToggle: document.getElementById('accessibilityToggle'),
    accessibilityMenu: document.getElementById('accessibilityMenu'),
    textToSpeechCheckbox: document.getElementById('textToSpeech'),
    dyslexiaFontCheckbox: document.getElementById('dyslexiaFont'),
    highContrastCheckbox: document.getElementById('highContrast'),
    slowPaceCheckbox: document.getElementById('slowPace'),
    largerTextCheckbox: document.getElementById('largerText')
};

// ============================================
// INICIALIZACIÓN
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('🎓 Sistema de Aprendizaje Adaptativo Iniciado');
    initializeEventListeners();
    loadSystemConfig();
    loadAccessibilitySettings();
    if (appState.accessibility.textToSpeech) {
        speakActiveScreenContent();
    }
});

async function loadSystemConfig() {
    try {
        const response = await fetch(`${CONFIG.API_URL}/config`, {
            method: 'GET'
        });
        if (!response.ok) return;
        const data = await response.json();
        if (data && Number.isInteger(data.total_questions) && data.total_questions > 0) {
            CONFIG.MAX_QUESTIONS_TRADITIONAL = data.total_questions;
            appState.totalQuestions = data.total_questions;
        }
    } catch (error) {
        console.warn('⚠️ No se pudo cargar /api/config:', error);
    }
}

function initializeEventListeners() {
    // Welcome Screen
    elements.continueBtn.addEventListener('click', handleContinueClick);
    elements.studentNameInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleContinueClick();
    });
    initializePeriodSelection();

    // Mode Selection
    elements.traditionalCard.querySelector('.btn').addEventListener('click', () => selectExamMode('tradicional'));
    elements.adaptiveCard.querySelector('.btn').addEventListener('click', () => selectExamMode('adaptativo'));
    elements.backToWelcome.addEventListener('click', goBackToWelcome);

    // Profile Screen (NUEVO)
    initializeProfileListeners();

    // Exam
    document.querySelectorAll('input[name="answer"]').forEach(radio => {
        radio.addEventListener('change', () => {
            elements.submitBtn.disabled = false;
        });
    });
    elements.submitBtn.addEventListener('click', handleAnswerSubmit);
    elements.nextBtn.addEventListener('click', handleNextQuestion);
    elements.cancelExamBtn.addEventListener('click', cancelExam);

    // Results
    elements.restartBtn.addEventListener('click', restartExam);
    elements.viewDetailsBtn.addEventListener('click', showExamDetails);

    // Details
    elements.backToResults.addEventListener('click', goBackToResults);

    // Error
    elements.errorRetry.addEventListener('click', retryAction);
    elements.errorHome.addEventListener('click', goHome);

    // Accessibility
    elements.accessibilityToggle.addEventListener('click', toggleAccessibilityMenu);
    elements.textToSpeechCheckbox.addEventListener('change', toggleTextToSpeech);
    elements.dyslexiaFontCheckbox.addEventListener('change', toggleDyslexiaFont);
    elements.highContrastCheckbox.addEventListener('change', toggleHighContrast);
    elements.slowPaceCheckbox.addEventListener('change', toggleSlowPace);
    elements.largerTextCheckbox.addEventListener('change', toggleLargerText);
}

// ============================================
// PANTALLA DE BIENVENIDA
// ============================================

function handleContinueClick() {
    const name = elements.studentNameInput.value.trim();
    const selected = document.querySelector('input[name="period"]:checked');
    const selectFallback = document.getElementById('periodSelect');
    const epoca = selected ? selected.value : (selectFallback ? selectFallback.value : '');

    if (!name || name.length < 3) {
        showError('El nombre debe tener al menos 3 caracteres');
        return;
    }
    if (!epoca) {
        showError('Debes elegir una época del Perú');
        return;
    }

    appState.studentName = name;
    appState.epoca = epoca;
    registerStudent(name);
}

async function registerStudent(name) {
    try {
        const response = await fetch(`${CONFIG.API_URL}/student/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Error al registrar estudiante');
        }

        showScreen('modeScreen');
    } catch (error) {
        console.error('Error:', error);
        showError(error.message);
    }
}

// ============================================
// SELECCIÓN DE MODO DE EXAMEN
// ============================================

/**
 * Selecciona el modo de examen y muestra la pantalla de perfil
 * @param {string} mode - 'tradicional' o 'adaptativo'
 */
function selectExamMode(mode) {
    appState.examMode = mode;
    if (mode === 'tradicional') {
        // En modo tradicional, ir directo al examen sin perfil ni gamificacion
        resetProfileState();
        initializeExamFromProfile();
        return;
    }
    resetProfileState();
    // Ir a pantalla de perfil para seleccionar avatar y estilo
    showScreen('profileScreen');
}

/**
 * Inicia el examen después de completar el perfil
 */
function initializeExamFromProfile() {
    appState.currentQuestion = 1;
    appState.correctAnswers = 0;
    appState.responses = [];
    appState.examInProgress = true;
    appState.currentLevel = 1;
    appState.highestLevel = 1;
    appState.examId = null;
    
    startExam();
}

async function startExam() {
    try {
        console.log('🚀 Iniciando examen con:', {
            studentName: appState.studentName,
            examMode: appState.examMode,
            avatar: appState.avatar,
            learningStyle: appState.learningStyle
        });

        const requestBody = {
            student_name: appState.studentName,
            exam_mode: appState.examMode,
            epoca: appState.epoca
        };

        if (appState.examMode === 'adaptativo') {
            requestBody.avatar = appState.avatar;
            requestBody.learning_style = appState.learningStyle;
        }

        const response = await fetch(`${CONFIG.API_URL}/exam/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestBody)
        });

        if (!response.ok) throw new Error('Error al iniciar examen');

        const data = await response.json();
        appState.examId = data.exam_id || null;
        appState.totalQuestions = data.total_questions || CONFIG.DEFAULT_TOTAL_QUESTIONS;
        appState.currentAttempt = 1;  // Resetear intentos al iniciar

        console.log('✅ Examen iniciado:', {
            totalQuestions: appState.totalQuestions,
            firstQuestion: data.question
        });

        displayQuestion(data);
        showScreen('examScreen');

        // Actualizar información de estudiante con avatar
        elements.studentAvatar.textContent = appState.avatar;
        elements.studentNameDisplay.textContent = appState.studentName;
        elements.examModeDisplay.textContent = 
            appState.examMode === 'tradicional' ? '📘 Tradicional' : '🤖 Adaptativo';

        // Inicializar display de nivel (solo adaptativo)
        updateExamModeUI();
        if (appState.examMode === 'adaptativo') {
            updateLevelDisplay();
        }

    } catch (error) {
        console.error('Error:', error);
        showError('Error al iniciar el examen. Por favor, intenta de nuevo.');
    }
}

// ============================================
// PANTALLA DEL EXAMEN
// ============================================

function displayQuestion(data) {
    elements.questionText.textContent = data.question;
    
    // Guardar ID y respuesta correcta
    appState.currentQuestionId = data.question_id;
    appState.currentQuestionCorrectAnswer = data.correct_answer;
    
    const options = data.options;
    elements.optionALabel.innerHTML = `A) ${options.A || options.a || ''}`;
    elements.optionBLabel.innerHTML = `B) ${options.B || options.b || ''}`;
    elements.optionCLabel.innerHTML = `C) ${options.C || options.c || ''}`;
    elements.optionDLabel.innerHTML = `D) ${options.D || options.d || ''}`;

    // Limpiar selección anterior
    document.querySelectorAll('input[name="answer"]').forEach(radio => {
        radio.checked = false;
        radio.disabled = false;
    });
    elements.submitBtn.disabled = true;
    elements.feedbackArea.classList.add('hidden');
    elements.nextBtn.style.display = 'none';

    // Actualizar barra de progreso
    updateProgressBar();

    // Text to Speech
    if (appState.accessibility.textToSpeech) {
        speakText(data.question);
    }

    // Slow Pace
    if (appState.accessibility.slowPace) {
        elements.questionText.style.animation = 'pulse 2s ease-in-out';
        applySlowPaceDelay();
    }
}

function applySlowPaceDelay() {
    const delay = CONFIG.SLOW_PACE_DELAY;
    const radios = document.querySelectorAll('input[name="answer"]');
    radios.forEach(radio => {
        radio.disabled = true;
    });
    elements.submitBtn.disabled = true;

    setTimeout(() => {
        radios.forEach(radio => {
            radio.disabled = false;
        });
        if (document.querySelector('input[name="answer"]:checked')) {
            elements.submitBtn.disabled = false;
        }
    }, delay);
}

function updateProgressBar() {
    // Asegurar que totalQuestions tenga un valor válido
    const total = appState.totalQuestions || CONFIG.DEFAULT_TOTAL_QUESTIONS;
    const current = appState.currentQuestion || 1;
    const percentage = (current / total) * 100;
    elements.progressFill.style.width = percentage + '%';
    elements.progressText.textContent = `${current}/${total}`;
}

async function handleAnswerSubmit() {
    const selectedAnswer = document.querySelector('input[name="answer"]:checked');
    if (!selectedAnswer) return;

    const answer = selectedAnswer.value;
    elements.submitBtn.disabled = true;

    // IMPORTANTE: Deshabilitar todos los radio buttons para NO permitir cambiar respuesta
    document.querySelectorAll('input[name="answer"]').forEach(radio => {
        radio.disabled = true;
    });

    try {
        const requestBody = {
            student_name: appState.studentName,
            exam_mode: appState.examMode,
            question_number: appState.currentQuestion,
            question_id: appState.currentQuestionId,
            exam_id: appState.examId,
            answer: answer,
            attempt_number: appState.currentAttempt,  // ENVIAR intento actual
            question: elements.questionText.textContent,
            correct_answer: appState.currentQuestionCorrectAnswer,
            question_options: {
                A: elements.optionALabel.textContent.replace('A) ', ''),
                B: elements.optionBLabel.textContent.replace('B) ', ''),
                C: elements.optionCLabel.textContent.replace('C) ', ''),
                D: elements.optionDLabel.textContent.replace('D) ', '')
            }
        };

        if (appState.examMode === 'adaptativo') {
            requestBody.student_profile = {
                avatar: appState.avatar,
                avatar_name: appState.avatarName,
                learning_style: appState.learningStyle,
                current_level: appState.highestLevel,
                level_name: LEVEL_SYSTEM[appState.highestLevel]?.name || 'Yachapakun (Aprendiz)'
            };
        }

        const response = await fetch(`${CONFIG.API_URL}/exam/answer`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(requestBody)
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || errorData.error || 'Error al procesar respuesta');
        }

        const data = await response.json();
        
        // Guardar respuesta
        appState.responses.push({
            question_id: appState.currentQuestionId,
            question: elements.questionText.textContent,
            answer: answer,
            correct_answer: appState.currentQuestionCorrectAnswer,
            is_correct: data.is_correct,
            feedback: appState.examMode === 'adaptativo' ? data.feedback : '',
            attempt: appState.currentAttempt
        });

        if (data.is_correct) {
            appState.correctAnswers++;
            appState.currentAttempt = 1;  // Reset para próxima pregunta
            if (appState.examMode === 'adaptativo') {
                calculateLevel();  // Actualizar nivel después de respuesta correcta
            }
        }

        // Mostrar retroalimentación solo en adaptativo
        if (appState.examMode === 'adaptativo') {
            elements.feedbackText.innerHTML = data.feedback || 'Procesando...';
            elements.feedbackArea.classList.remove('hidden');

            // Text to Speech para retroalimentación
            if (appState.accessibility.textToSpeech) {
                speakText(data.feedback);
            }
        }

        // LÓGICA ANDAMIAJE
        if (appState.examMode === 'adaptativo') {
            if (data.is_correct) {
                // Respuesta correcta: siguiente pregunta
                if (data.next_question) {
                    elements.nextBtn.style.display = 'block';
                    elements.nextBtn.textContent = 'Siguiente Pregunta →';
                    appState.nextQuestionData = {
                        question_id: data.next_question_id,
                        question: data.next_question,
                        options: data.next_options,
                        correct_answer: data.next_correct_answer,
                        difficulty: data.next_difficulty
                    };
                } else {
                    setTimeout(() => finishExam(), 2000);
                }
            } else if (data.allow_retry) {
                // Primer error: Permitir reintento CON OPCIONES BARAJEADAS
                elements.nextBtn.style.display = 'block';
                elements.nextBtn.textContent = '🔄 Intentalo otra vez';
                appState.currentAttempt = 2;
                
                // Guardar pregunta con opciones barajeadas para reintento
                appState.nextQuestionData = {
                    question_id: appState.currentQuestionId,
                    question: data.retry_question || elements.questionText.textContent,
                    options: data.retry_options,  // Opciones barajeadas
                    correct_answer: data.retry_correct_answer,
                };
            } else {
                // Segundo error: Siguiente pregunta
                if (data.next_question) {
                    elements.nextBtn.style.display = 'block';
                    elements.nextBtn.textContent = 'Siguiente Pregunta →';
                    appState.nextQuestionData = {
                        question_id: data.next_question_id,
                        question: data.next_question,
                        options: data.next_options,
                        correct_answer: data.next_correct_answer,
                        difficulty: data.next_difficulty
                    };
                    appState.currentAttempt = 1;  // Reset
                } else {
                    setTimeout(() => finishExam(), 2000);
                }
            }
        } else {
            // EXAMEN TRADICIONAL
            if (data.next_question) {
                appState.nextQuestionData = {
                    question_id: data.next_question_id,
                    question: data.next_question,
                    options: data.next_options,
                    correct_answer: data.next_correct_answer,
                };
            } else {
                appState.nextQuestionData = null;
            }
            
            // En tradicional no hay feedback ni pausa: avanzar automaticamente
            setTimeout(() => {
                if (appState.currentQuestion < appState.totalQuestions && appState.nextQuestionData) {
                    handleNextQuestion();
                } else {
                    finishExam();
                }
            }, 300);
        }

    } catch (error) {
        console.error('Error:', error);
        elements.feedbackText.textContent = `Error: ${error.message}`;
        elements.feedbackArea.classList.remove('hidden');
        // Re-habilitar si hay error
        document.querySelectorAll('input[name="answer"]').forEach(radio => {
            radio.disabled = false;
        });
        elements.submitBtn.disabled = false;
    }
}

function handleNextQuestion() {
    // Verificar si es reintento (botón dice "Intentalo otra vez")
    const isRetry = elements.nextBtn.textContent.includes('Intentalo');
    
    if (!isRetry) {
        // Es siguiente pregunta: incrementar contador
        appState.currentQuestion++;
    }

    if (appState.currentQuestion > appState.totalQuestions) {
        finishExam();
        return;
    }

    // Usar datos de siguiente pregunta que ya vienen en la respuesta anterior
    if (appState.nextQuestionData) {
        displayQuestion(appState.nextQuestionData);
        appState.nextQuestionData = null;
        elements.feedbackArea.classList.add('hidden');
        elements.nextBtn.style.display = 'none';
        
        // Re-habilitar los radios y el botón para la nueva pregunta
        document.querySelectorAll('input[name="answer"]').forEach(radio => {
            radio.disabled = false;
        });
        elements.submitBtn.disabled = false;
    } else if (!isRetry) {
        // Si no hay siguientes datos y no es reintento: error
        console.warn('No hay datos de siguiente pregunta');
        showError('Error al cargar la siguiente pregunta.');
    } else {
        // Es reintento: limpiar y re-habilitar para misma pregunta
        elements.feedbackArea.classList.add('hidden');
        elements.nextBtn.style.display = 'none';
        document.querySelectorAll('input[name="answer"]').forEach(radio => {
            radio.disabled = false;
            radio.checked = false;
        });
        elements.submitBtn.disabled = false;
    }
}

// FUNCIONES DEPRECADAS - AHORA LA SIGUIENTE PREGUNTA VIENE EN LA RESPUESTA DE /api/exam/answer
// async function loadTraditionalQuestion(questionNumber) {
//     // Las preguntas tradicionales ya están en el servidor
//     // Aquí se simula obteniéndolas por número
//     try {
//         const response = await fetch(`${CONFIG.API_URL}/exam/start`, {
//             method: 'POST',
//             headers: { 'Content-Type': 'application/json' },
//             body: JSON.stringify({
//                 student_name: appState.studentName,
//                 exam_mode: 'tradicional'
//             })
//         });
//
//         const data = await response.json();
//         // En una implementación real, esto traería la pregunta específica
//         displayQuestion(data);
//     } catch (error) {
//         console.error('Error:', error);
//     }
// }
//
// async function loadAdaptiveQuestion() {
//     try {
//         const response = await fetch(`${CONFIG.API_URL}/exam/start`, {
//             method: 'POST',
//             headers: { 'Content-Type': 'application/json' },
//             body: JSON.stringify({
//                 student_name: appState.studentName,
//                 exam_mode: 'adaptativo'
//             })
//         });
//
//         const data = await response.json();
//         displayQuestion(data);
//     } catch (error) {
//         console.error('Error:', error);
//     }
// }

// ============================================
// FINALIZACIÓN DEL EXAMEN
// ============================================

async function finishExam() {
    try {
        // Asegurar que tenemos valores válidos
        const totalQuestions = appState.totalQuestions || CONFIG.DEFAULT_TOTAL_QUESTIONS;
        const correctAnswers = appState.correctAnswers || 0;
        
        console.log('📊 Finalizando examen:', {
            student: appState.studentName,
            mode: appState.examMode,
            total: totalQuestions,
            correct: correctAnswers,
            responses: appState.responses.length
        });

        // Validación previa
        if (!appState.studentName || appState.studentName.trim() === '') {
            console.error('❌ Error: studentName vacío');
            throw new Error('Nombre de estudiante no disponible. Por favor, recarga la página.');
        }

        const response = await fetch(`${CONFIG.API_URL}/exam/finish`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                student_name: appState.studentName,
                exam_mode: appState.examMode,
                exam_id: appState.examId,
                total_questions: totalQuestions,
                correct_answers: correctAnswers,
                responses: appState.responses
            })
        });

        if (!response.ok) {
            const errorData = await response.json();
            console.error('❌ Error del servidor:', errorData);
            throw new Error(errorData.error || 'Error al finalizar examen');
        }

        const data = await response.json();
        console.log('✅ Respuesta del servidor:', data);
        displayResults(data);

    } catch (error) {
        console.error('❌ Error al finalizar:', error);
        showError(`Error al finalizar el examen: ${error.message}`);
    }
}

function displayResults(data) {
    // Proteger contra división por cero
    const total = data.total_questions || appState.totalQuestions || CONFIG.DEFAULT_TOTAL_QUESTIONS;
    const correct = data.correct_answers || 0;
    const percentage = total > 0 ? ((correct / total) * 100).toFixed(2) : '0.00';

    // Mostrar avatar y nivel solo en modo adaptativo
    if (appState.examMode === 'adaptativo') {
        if (elements.resultAvatar) {
            elements.resultAvatar.textContent = appState.avatar || '🎓';
        }
        const finalLevel = LEVEL_SYSTEM[appState.highestLevel];
        if (elements.resultLevelBadge) {
            if (elements.resultLevelIcon) {
                elements.resultLevelIcon.textContent = finalLevel.icon;
            }
            if (elements.resultLevelName) {
                elements.resultLevelName.textContent = finalLevel.name;
            }
            elements.resultLevelBadge.classList.remove('hidden');
        }
        if (elements.resultsProfile) {
            elements.resultsProfile.classList.remove('hidden');
        }
        if (elements.aiFeedbackBox) {
            elements.aiFeedbackBox.classList.remove('hidden');
        }
        if (elements.viewDetailsBtn) {
            elements.viewDetailsBtn.classList.remove('hidden');
        }
    } else {
        if (elements.resultAvatar) {
            elements.resultAvatar.textContent = '';
        }
        if (elements.resultLevelBadge) {
            elements.resultLevelBadge.classList.add('hidden');
        }
        if (elements.resultsProfile) {
            elements.resultsProfile.classList.add('hidden');
        }
        if (elements.aiFeedbackBox) {
            elements.aiFeedbackBox.classList.add('hidden');
        }
        if (elements.viewDetailsBtn) {
            elements.viewDetailsBtn.classList.add('hidden');
        }
    }

    elements.resultStudentName.textContent = data.student_name || appState.studentName;
    elements.resultExamMode.textContent = 
        data.exam_mode === 'tradicional' ? '📘 Examen Tradicional' : '🤖 Examen Adaptativo';
    elements.resultScore.textContent = `${percentage}%`;
    elements.resultCorrectAnswers.textContent = 
        `Respondiste correctamente ${correct} de ${total} preguntas`;
    elements.resultAssessment.textContent = data.assessment || '¡Buen trabajo!';
    elements.resultDate.textContent = new Date().toLocaleDateString('es-ES');

    // Mostrar feedback personalizado de IA solo en adaptativo
    if (appState.examMode === 'adaptativo') {
        if (data.ai_feedback) {
            elements.aiFeedbackText.innerHTML = formatAIFeedback(data.ai_feedback);
            elements.aiFeedbackSource.textContent = data.ai_used 
                ? '🤖 Generado por Azure AI' 
                : '💡 Retroalimentación del sistema';
        } else {
            elements.aiFeedbackText.textContent = 'Sigue practicando para mejorar cada día. ¡Tú puedes!';
            elements.aiFeedbackSource.textContent = '';
        }
    }

    showScreen('resultsScreen');

    // Text to Speech
    if (appState.accessibility.textToSpeech) {
        speakText(`Tu puntuación es ${percentage} por ciento. ${data.assessment}`);
    }
}

/**
 * Formatea el feedback de IA para HTML
 */
function formatAIFeedback(feedback) {
    // Convertir saltos de línea a <br> y preservar emojis
    return feedback
        .split('\n')
        .filter(line => line.trim() !== '')
        .map(line => `<p style="margin: 8px 0;">${line}</p>`)
        .join('');
}

// ============================================
// DETALLES DEL EXAMEN
// ============================================

function showExamDetails() {
    if (appState.examMode === 'tradicional') {
        return;
    }
    let detailsHTML = '';

    appState.responses.forEach((response, index) => {
        const isCorrect = response.is_correct;
        const statusClass = isCorrect ? 'correct' : 'incorrect';
        const statusText = isCorrect ? '✓ Correcto' : '✗ Incorrecto';

        detailsHTML += `
            <div class="detail-item">
                <div class="detail-question">Pregunta ${index + 1}</div>
                <div class="detail-answer"><strong>Pregunta:</strong> ${response.question}</div>
                <div class="detail-answer"><strong>Tu respuesta:</strong> ${response.answer}</div>
                <div class="detail-answer"><strong>Respuesta correcta:</strong> ${response.correct_answer}</div>
                <span class="detail-status ${statusClass}">${statusText}</span>
            </div>
        `;
    });

    elements.detailsList.innerHTML = detailsHTML;
    showScreen('detailsScreen');
}

// ============================================
// CONTROLES DE PANTALLA
// ============================================

function showScreen(screenName) {
    // Ocultar todas las pantallas
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });

    // Mostrar pantalla solicitada
    const screenElement = document.getElementById(screenName);
    if (screenElement) {
        screenElement.classList.add('active');
    }

    if (appState.accessibility.textToSpeech) {
        speakScreenContent(screenName);
    }
}

function goBackToWelcome() {
    resetExamState();
    resetProfileState();
    elements.studentNameInput.value = '';
    resetPeriodSelection();
    appState.studentName = '';
    appState.epoca = '';
    appState.examInProgress = false;
    showScreen('welcomeScreen');
}

function resetExamState() {
    appState.currentQuestion = 1;
    appState.correctAnswers = 0;
    appState.responses = [];
    appState.currentQuestionId = null;
    appState.currentQuestionCorrectAnswer = null;
    appState.nextQuestionData = null;
    appState.currentAttempt = 1;
}

function cancelExam() {
    if (confirm('¿Estás seguro de que quieres cancelar el examen? Perderás tu progreso.')) {
        resetExamState();
        goBackToWelcome();
    }
}

function restartExam() {
    goBackToWelcome();
}

function goBackToResults() {
    showScreen('resultsScreen');
}

function goHome() {
    goBackToWelcome();
}

function retryAction() {
    goHome();
}

function showError(message) {
    elements.errorMessage.textContent = message;
    showScreen('errorScreen');
}

// ============================================
// ACCESIBILIDAD
// ============================================

function toggleAccessibilityMenu() {
    elements.accessibilityMenu.classList.toggle('hidden');
}

function toggleTextToSpeech(e) {
    appState.accessibility.textToSpeech = e.target.checked;
    saveAccessibilitySettings();
    if (appState.accessibility.textToSpeech) {
        speakActiveScreenContent();
    } else {
        window.speechSynthesis.cancel();
    }
}

function toggleDyslexiaFont(e) {
    appState.accessibility.dyslexiaFont = e.target.checked;
    document.body.classList.toggle('dyslexia-font', e.target.checked);
    saveAccessibilitySettings();
}

function toggleHighContrast(e) {
    appState.accessibility.highContrast = e.target.checked;
    document.body.classList.toggle('high-contrast', e.target.checked);
    saveAccessibilitySettings();
}

function toggleSlowPace(e) {
    appState.accessibility.slowPace = e.target.checked;
    saveAccessibilitySettings();
}

function toggleLargerText(e) {
    appState.accessibility.largerText = e.target.checked;
    document.body.classList.toggle('large-text', e.target.checked);
    saveAccessibilitySettings();
}

function saveAccessibilitySettings() {
    localStorage.setItem('accessibility', JSON.stringify(appState.accessibility));
}

function loadAccessibilitySettings() {
    const saved = localStorage.getItem('accessibility');
    if (saved) {
        const settings = JSON.parse(saved);
        appState.accessibility = { ...appState.accessibility, ...settings };
    }

    // Aplicar configuraciones
    if (appState.accessibility.dyslexiaFont) document.body.classList.add('dyslexia-font');
    if (appState.accessibility.highContrast) document.body.classList.add('high-contrast');
    if (appState.accessibility.largerText) document.body.classList.add('large-text');

    // Actualizar controles
    elements.textToSpeechCheckbox.checked = appState.accessibility.textToSpeech || false;
    elements.dyslexiaFontCheckbox.checked = appState.accessibility.dyslexiaFont || false;
    elements.highContrastCheckbox.checked = appState.accessibility.highContrast || false;
    elements.slowPaceCheckbox.checked = appState.accessibility.slowPace || false;
    elements.largerTextCheckbox.checked = appState.accessibility.largerText || false;
}

// ============================================
// TEXT-TO-SPEECH
// ============================================

function speakText(text) {
    if ('speechSynthesis' in window) {
        // Cancelar speech anterior si existe
        window.speechSynthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = 'es-ES';
        utterance.rate = 0.9;
        utterance.pitch = 1.0;
        utterance.volume = 1.0;

        window.speechSynthesis.speak(utterance);
    }
}

// ============================================
// SELECCION DE EPOCA
// ============================================

function initializePeriodSelection() {
    const cards = document.querySelectorAll('.period-card');
    cards.forEach(card => {
        const input = card.querySelector('input[type="radio"]');
        if (!input) return;

        card.addEventListener('click', () => {
            input.checked = true;
            setSelectedPeriod(card, input.value);
        });

        input.addEventListener('change', () => {
            if (input.checked) {
                setSelectedPeriod(card, input.value);
            }
        });
    });
}

function setSelectedPeriod(selectedCard, value) {
    document.querySelectorAll('.period-card').forEach(card => {
        const isSelected = card === selectedCard;
        card.classList.toggle('selected', isSelected);
        card.setAttribute('aria-checked', isSelected ? 'true' : 'false');
    });
    appState.epoca = value;
}

function resetPeriodSelection() {
    document.querySelectorAll('.period-card').forEach(card => {
        card.classList.remove('selected');
        card.setAttribute('aria-checked', 'false');
        const input = card.querySelector('input[type="radio"]');
        if (input) input.checked = false;
    });
}

function getActiveScreenId() {
    const active = document.querySelector('.screen.active');
    return active ? active.id : '';
}

function speakActiveScreenContent() {
    const screenId = getActiveScreenId();
    if (screenId) {
        speakScreenContent(screenId);
    }
}

function speakScreenContent(screenId) {
    if (!appState.accessibility.textToSpeech) return;

    let text = '';

    switch (screenId) {
        case 'welcomeScreen': {
            const title = document.querySelector('#welcomeScreen h1')?.textContent || '';
            const subtitle = document.querySelector('#welcomeScreen h2')?.textContent || '';
            const prompt = document.querySelector('#welcomeScreen label[for="studentName"]')?.textContent || '';
            const periodPrompt = document.querySelector('#periodLabel')?.textContent || '';
            text = `${title}. ${subtitle}. ${prompt}. ${periodPrompt}.`;
            break;
        }
        case 'modeScreen': {
            const title = document.querySelector('#modeScreen h1')?.textContent || '';
            const prompt = document.querySelector('#modeScreen p')?.textContent || '';
            const traditional = document.querySelector('#traditionalCard h3')?.textContent || 'Examen Tradicional';
            const adaptive = document.querySelector('#adaptiveCard h3')?.textContent || 'Examen Adaptativo';
            text = `${title}. ${prompt}. Opciones: ${traditional} o ${adaptive}.`;
            break;
        }
        case 'profileScreen': {
            const title = document.querySelector('#profileScreen h1')?.textContent || '';
            const section1 = document.querySelectorAll('#profileScreen h2')?.[0]?.textContent || '';
            const section2 = document.querySelectorAll('#profileScreen h2')?.[1]?.textContent || '';
            text = `${title}. ${section1}. ${section2}.`;
            break;
        }
        case 'resultsScreen': {
            const title = document.querySelector('#resultsScreen h1')?.textContent || '';
            const score = elements.resultScore?.textContent || '';
            const assessment = elements.resultAssessment?.textContent || '';
            text = `${title}. Tu puntuacion es ${score}. ${assessment}.`;
            break;
        }
        case 'errorScreen': {
            const title = document.querySelector('#errorScreen h1')?.textContent || '';
            const message = elements.errorMessage?.textContent || '';
            text = `${title}. ${message}.`;
            break;
        }
        default:
            return;
    }

    if (text.trim()) {
        speakText(text);
    }
}

// ============================================
// SISTEMA DE PERFIL - Avatar y Preferencia de Aprendizaje
// ============================================

/**
 * Inicializa los event listeners de la pantalla de perfil
 */
function initializeProfileListeners() {
    // Selección de Avatar
    const avatarCards = document.querySelectorAll('.avatar-card');
    avatarCards.forEach(card => {
        card.addEventListener('click', () => selectAvatar(card));
    });

    // Selección de Estilo de Aprendizaje
    const learningCards = document.querySelectorAll('.learning-card');
    learningCards.forEach(card => {
        card.addEventListener('click', () => selectLearningStyle(card));
    });

    // Botones de navegación
    if (elements.backToMode) {
        elements.backToMode.addEventListener('click', () => showScreen('modeScreen'));
    }
    if (elements.startExamBtn) {
        elements.startExamBtn.addEventListener('click', initializeExamFromProfile);
    }
}

/**
 * Maneja la selección de avatar
 * @param {HTMLElement} card - Tarjeta de avatar seleccionada
 */
function selectAvatar(card) {
    // Remover selección anterior
    document.querySelectorAll('.avatar-card').forEach(c => c.classList.remove('selected'));
    
    // Seleccionar nuevo avatar
    card.classList.add('selected');
    appState.avatar = card.dataset.avatar;
    appState.avatarName = card.dataset.name;
    
    console.log('🎭 Avatar seleccionado:', appState.avatar, appState.avatarName);
    
    // Actualizar resumen y verificar si puede comenzar
    updateProfileSummary();
    checkProfileComplete();
}

/**
 * Maneja la selección de estilo de aprendizaje
 * @param {HTMLElement} card - Tarjeta de estilo seleccionada
 */
function selectLearningStyle(card) {
    // Remover selección anterior
    document.querySelectorAll('.learning-card').forEach(c => c.classList.remove('selected'));
    
    // Seleccionar nuevo estilo
    card.classList.add('selected');
    appState.learningStyle = card.dataset.style;
    
    console.log('📚 Estilo de aprendizaje:', appState.learningStyle);
    
    // Actualizar resumen y verificar si puede comenzar
    updateProfileSummary();
    checkProfileComplete();
}

/**
 * Actualiza el resumen del perfil seleccionado
 */
function updateProfileSummary() {
    if (appState.avatar && appState.learningStyle) {
        const styleNames = {
            'detailed': 'Explicaciones Detalladas',
            'examples': 'Con Ejemplos',
            'brief': 'Breve y Directo'
        };
        
        elements.summaryAvatar.textContent = `${appState.avatar} ${appState.avatarName}`;
        elements.summaryStyle.textContent = `| ${styleNames[appState.learningStyle]}`;
        elements.profileSummary.classList.remove('hidden');
    }
}

/**
 * Verifica si el perfil está completo para habilitar el botón de inicio
 */
function checkProfileComplete() {
    const isComplete = appState.avatar && appState.learningStyle;
    elements.startExamBtn.disabled = !isComplete;
    
    if (isComplete) {
        elements.startExamBtn.classList.add('pulse-animation');
    }
}

// ============================================
// SISTEMA DE NIVELES
// ============================================

/**
 * Calcula y actualiza el nivel del estudiante basado en su desempeño
 * REGLA: El nivel se asigna por porcentaje actual
 */
function calculateLevel() {
    const totalAnswered = appState.currentQuestion - 1;
    if (totalAnswered === 0) return;
    
    const totalQuestions = appState.totalQuestions || CONFIG.DEFAULT_TOTAL_QUESTIONS;
    const totalLevels = Object.keys(LEVEL_SYSTEM).length;
    const ratio = appState.correctAnswers / totalQuestions;
    let newLevel = Math.ceil(ratio * totalLevels);
    if (newLevel < 1) newLevel = 1;
    if (newLevel > totalLevels) newLevel = totalLevels;
    
    const previousLevel = appState.highestLevel;
    appState.highestLevel = newLevel;
    appState.currentLevel = newLevel;
    
    // Animación solo si sube
    if (newLevel > previousLevel) {
        showLevelUpAnimation(newLevel);
    }
    
    updateLevelDisplay();
}

/**
 * Actualiza la visualización del nivel en la interfaz
 */
function updateLevelDisplay() {
    const level = LEVEL_SYSTEM[appState.highestLevel];
    
    if (elements.levelBadge) {
        elements.levelBadge.textContent = level.icon;
        elements.levelBadge.style.backgroundColor = level.color;
    }
    if (elements.levelText) {
        elements.levelText.textContent = `Nivel ${appState.highestLevel}: ${level.name}`;
        elements.levelText.title = level.desc;
    }
    if (elements.levelDisplay) {
        elements.levelDisplay.style.borderColor = level.color;
    }
}

/**
 * Muestra animación cuando el estudiante sube de nivel
 * @param {number} newLevel - Nuevo nivel alcanzado
 */
function showLevelUpAnimation(newLevel) {
    const level = LEVEL_SYSTEM[newLevel];
    
    // Crear elemento de notificación
    const notification = document.createElement('div');
    notification.className = 'level-up-notification';
    notification.innerHTML = `
        <div class="level-up-content">
            <span class="level-up-icon">${level.icon}</span>
            <div class="level-up-texts">
                <span class="level-up-text">¡Subiste a ${level.name}!</span>
                <span class="level-up-desc">${level.desc}</span>
            </div>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Animar y remover
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 500);
    }, 2500);
    
    // Sonido opcional (si está habilitado TTS)
    if (appState.accessibility.textToSpeech) {
        speakText(`¡Felicidades! Has subido al nivel ${level.name}`);
    }
}

// ============================================
// GENERADOR DE FEEDBACK ADAPTATIVO
// ============================================

/**
 * Genera feedback personalizado según el perfil del estudiante
 * @param {boolean} isCorrect - Si la respuesta fue correcta
 * @param {string} baseFeedback - Feedback base del servidor
 * @returns {string} Feedback personalizado
 */
function generateAdaptiveFeedback(isCorrect, baseFeedback) {
    const avatar = AVATARS[appState.avatar] || AVATARS['🐢'];
    const level = LEVEL_SYSTEM[appState.highestLevel];
    
    let prefix = '';
    let suffix = '';
    
    // Personalización según avatar
    prefix = `${appState.avatar} `;
    
    // Personalización según nivel
    if (isCorrect) {
        if (appState.highestLevel === 1) {
            suffix = ` ${avatar.encouragement}`;
        } else if (appState.highestLevel === 2) {
            suffix = ' ¡Buen avance, guerrero!';
        } else if (appState.highestLevel === 3) {
            suffix = ' ¡Tu esfuerzo te está llevando lejos!';
        } else if (appState.highestLevel === 4) {
            suffix = ' ¡Tu conocimiento ya domina un gran territorio!';
        } else {
            suffix = ' ¡Has conquistado la historia del Perú!';
        }
    } else {
        if (appState.highestLevel === 1) {
            suffix = ' No te preocupes, cada error es una oportunidad de aprender.';
        } else if (appState.highestLevel === 2) {
            suffix = ' Un pequeño tropiezo, ¡pero tú puedes!';
        } else if (appState.highestLevel === 3) {
            suffix = ' Respira, revisa y sigue adelante.';
        } else if (appState.highestLevel === 4) {
            suffix = ' Hasta los grandes líderes aprenden de sus errores.';
        } else {
            suffix = ' Incluso un general aprende en cada batalla.';
        }
    }
    
    // Adaptar según estilo de aprendizaje
    let adaptedFeedback = baseFeedback;
    if (appState.learningStyle === 'brief' && baseFeedback.length > 150) {
        // Acortar el feedback para estilo breve
        adaptedFeedback = baseFeedback.split('.').slice(0, 2).join('.') + '.';
    }
    
    return prefix + adaptedFeedback + suffix;
}

/**
 * Obtiene el prefijo de estilo para enviar al backend
 * @returns {string} Descripción del estilo de aprendizaje
 */
function getLearningStylePrompt() {
    const styles = {
        'detailed': 'explicación detallada con contexto histórico',
        'examples': 'explicación con ejemplos simples y comparaciones del día a día',
        'brief': 'explicación breve y directa, máximo 2 oraciones'
    };
    return styles[appState.learningStyle] || styles['examples'];
}

// ============================================
// UTILIDADES
// ============================================

/**
 * Resetea el estado del perfil
 */
function resetProfileState() {
    appState.avatar = '';
    appState.avatarName = '';
    appState.learningStyle = '';
    appState.currentLevel = 1;
    appState.highestLevel = 1;
    
    // Limpiar selecciones visuales
    document.querySelectorAll('.avatar-card').forEach(c => c.classList.remove('selected'));
    document.querySelectorAll('.learning-card').forEach(c => c.classList.remove('selected'));
    
    if (elements.profileSummary) {
        elements.profileSummary.classList.add('hidden');
    }
    if (elements.startExamBtn) {
        elements.startExamBtn.disabled = true;
        elements.startExamBtn.classList.remove('pulse-animation');
    }
}

function updateExamModeUI() {
    const isTraditional = appState.examMode === 'tradicional';

    if (elements.studentAvatar) {
        elements.studentAvatar.textContent = isTraditional ? '' : appState.avatar;
        elements.studentAvatar.classList.toggle('hidden', isTraditional);
    }
    if (elements.levelDisplay) {
        elements.levelDisplay.classList.toggle('hidden', isTraditional);
    }
    if (elements.progressMotivation) {
        elements.progressMotivation.classList.toggle('hidden', isTraditional);
    }
    if (elements.feedbackArea) {
        elements.feedbackArea.classList.toggle('hidden', isTraditional);
    }
    if (elements.viewDetailsBtn) {
        elements.viewDetailsBtn.classList.toggle('hidden', isTraditional);
    }
}

console.log('✓ Script de frontend cargado correctamente');
console.log('🌐 API: ' + CONFIG.API_URL);
console.log('👤 Estado global de aplicación inicializado');
console.log('🎭 Sistema de perfiles y niveles habilitado');
