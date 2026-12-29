pipeline {
    agent any
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Install dependencies') {
            steps { sh 'python -m pip install -r requirements.txt' }
        }
        stage('Syntax check') {
            steps { sh 'python -m compileall -q .' }
        }
        stage('Security scan') {
            steps {
                sh 'python -m pip install bandit'
                sh 'bandit -r modules app.py -ll'
            }
        }
    }
    post {
        always { echo 'Pipeline checks completed. Review reports before deployment.' }
    }
}
