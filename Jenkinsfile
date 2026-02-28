pipeline {
    agent any
    
    // ============================================================================
    // TRIGGERS - When the pipeline runs automatically
    // ============================================================================
    // Uncomment and configure the triggers you want:
    
    triggers {
        // Option 1: Poll SCM (checks repository for changes every X minutes)
        // pollSCM('H/5 * * * *')  // Every 5 minutes
        
        // Option 2: Cron schedule (runs at specific times)
        // cron('H 2 * * *')  // Daily at 2 AM
        
        // Option 3: GitHub/GitLab webhook (configured in repository settings)
        // This is typically handled via webhook, not in Jenkinsfile
        
        // Option 4: Upstream job completion
        // upstream(upstreamProjects: 'other-job-name', threshold: hudson.model.Result.SUCCESS)
    }
    
    environment {
        PYTHON_VERSION = '3.9'
        VENV_PATH = "${WORKSPACE}/.venv"
        TEST_RESULTS_DIR = "${WORKSPACE}/test-results"
        LOG_DIR = "${WORKSPACE}/logs"
    }
    
    options {
        timeout(time: 30, unit: 'MINUTES')
        timestamps()
        ansiColor('xterm')
    }
    
    stages {
        stage('Checkout') {
            steps {
                script {
                    echo "Checking out code from repository..."
                    checkout scm
                }
            }
        }
        
        stage('Setup Environment') {
            steps {
                script {
                    echo "Setting up Python environment..."
                    sh '''
                        python3 -m venv ${VENV_PATH} || python -m venv ${VENV_PATH}
                        source ${VENV_PATH}/bin/activate || ${VENV_PATH}\\Scripts\\activate
                        pip install --upgrade pip
                        pip install -r requirements.txt
                    '''
                }
            }
        }
        
        stage('Environment Validation') {
            steps {
                script {
                    echo "Validating environment variables..."
                    sh '''
                        source ${VENV_PATH}/bin/activate || ${VENV_PATH}\\Scripts\\activate
                        python -c "from config import MYSQL_CONFIG; print('DB Config:', MYSQL_CONFIG['host'], MYSQL_CONFIG['database'])"
                    '''
                }
            }
        }
        
        stage('Database Connection Test') {
            steps {
                script {
                    echo "Testing database connection..."
                    sh '''
                        source ${VENV_PATH}/bin/activate || ${VENV_PATH}\\Scripts\\activate
                        python -c "
                        from db_extract import get_connection
                        conn = get_connection()
                        print('Database connection successful!')
                        conn.close()
                        "
                    '''
                }
            }
        }
        
        stage('Run Tests') {
            steps {
                script {
                    echo "Running pytest test suite..."
                    sh '''
                        source ${VENV_PATH}/bin/activate || ${VENV_PATH}\\Scripts\\activate
                        mkdir -p ${TEST_RESULTS_DIR}
                        mkdir -p ${LOG_DIR}
                        
                        # Run tests with JUnit XML output for Jenkins
                        pytest tests/ \
                            --junitxml=${TEST_RESULTS_DIR}/junit.xml \
                            --html=${TEST_RESULTS_DIR}/report.html \
                            --self-contained-html \
                            -v \
                            --tb=short \
                            --durations=10 \
                            --maxfail=5 \
                            || true
                    '''
                }
            }
            post {
                always {
                    // Archive test results
                    junit "${TEST_RESULTS_DIR}/junit.xml"
                    publishHTML([
                        reportName: 'Test Report',
                        reportDir: "${TEST_RESULTS_DIR}",
                        reportFiles: 'report.html',
                        keepAll: true
                    ])
                    
                    // Archive logs
                    archiveArtifacts artifacts: 'test_execution.log', allowEmptyArchive: true
                    archiveArtifacts artifacts: 'logs/**/*', allowEmptyArchive: true
                }
            }
        }
        
        stage('Test Categories') {
            parallel {
                stage('Primary Key Tests') {
                    steps {
                        script {
                            echo "Running Primary Key tests..."
                            sh '''
                                source ${VENV_PATH}/bin/activate || ${VENV_PATH}\\Scripts\\activate
                                pytest tests/ -m primary_key -v --tb=short || true
                            '''
                        }
                    }
                }
                
                stage('Foreign Key Tests') {
                    steps {
                        script {
                            echo "Running Foreign Key tests..."
                            sh '''
                                source ${VENV_PATH}/bin/activate || ${VENV_PATH}\\Scripts\\activate
                                pytest tests/ -m foreign_key -v --tb=short || true
                            '''
                        }
                    }
                }
                
                stage('Business Rule Tests') {
                    steps {
                        script {
                            echo "Running Business Rule tests..."
                            sh '''
                                source ${VENV_PATH}/bin/activate || ${VENV_PATH}\\Scripts\\activate
                                pytest tests/ -m business_rule -v --tb=short || true
                            '''
                        }
                    }
                }
            }
        }
        
        stage('Generate Test Summary') {
            steps {
                script {
                    echo "Generating test summary..."
                    sh '''
                        source ${VENV_PATH}/bin/activate || ${VENV_PATH}\\Scripts\\activate
                        pytest tests/ --collect-only -q > ${TEST_RESULTS_DIR}/test_collection.txt || true
                    '''
                }
            }
        }
    }
    
    post {
        always {
            script {
                echo "Pipeline execution completed."
                echo "Test results available in: ${TEST_RESULTS_DIR}"
                echo "Logs available in: ${LOG_DIR}"
            }
        }
        success {
            echo "✅ Pipeline succeeded!"
            emailext(
                subject: "✅ Test Pipeline Succeeded: ${env.JOB_NAME} - ${env.BUILD_NUMBER}",
                body: "Test execution completed successfully.\n\nBuild: ${env.BUILD_URL}",
                to: "${env.CHANGE_AUTHOR_EMAIL ?: 'dev-team@example.com'}"
            )
        }
        failure {
            echo "❌ Pipeline failed!"
            emailext(
                subject: "❌ Test Pipeline Failed: ${env.JOB_NAME} - ${env.BUILD_NUMBER}",
                body: "Test execution failed. Please check the build logs.\n\nBuild: ${env.BUILD_URL}",
                to: "${env.CHANGE_AUTHOR_EMAIL ?: 'dev-team@example.com'}"
            )
        }
        unstable {
            echo "⚠️ Pipeline unstable!"
        }
    }
}
