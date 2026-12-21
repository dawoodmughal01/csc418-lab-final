pipeline {
    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
    }

    environment {
        REPOSITORY_URL = 'https://github.com/dawoodmughal01/csc418-lab-final.git'
    }

    stages {
        stage('Code Fetch') {
            steps {
                deleteDir()

                git branch: 'main',
                    url: "${REPOSITORY_URL}"

                sh '''
                    echo "Repository: $REPOSITORY_URL"
                    echo "Current branch:"
                    git branch --show-current
                    echo "Latest commit:"
                    git log -1 --oneline
                    echo "Checkout status:"
                    git status --short
                '''
            }
        }

        stage('Build Microservices') {
            steps {
                sh '''
                    docker build -t csc418-frontend:${BUILD_NUMBER} frontend
                    docker build -t csc418-task-service:${BUILD_NUMBER} task-service
                    docker build -t csc418-stats-service:${BUILD_NUMBER} stats-service

                    docker images | grep csc418
                '''
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    rm -rf test-results
                    mkdir -p test-results

                    docker run --rm \
                      -v "$WORKSPACE/test-results:/results" \
                      csc418-frontend:${BUILD_NUMBER} \
                      pytest -q --junitxml=/results/frontend.xml

                    docker run --rm \
                      -v "$WORKSPACE/test-results:/results" \
                      csc418-task-service:${BUILD_NUMBER} \
                      pytest -q --junitxml=/results/task-service.xml

                    docker run --rm \
                      -v "$WORKSPACE/test-results:/results" \
                      csc418-stats-service:${BUILD_NUMBER} \
                      pytest -q --junitxml=/results/stats-service.xml
                '''
            }

            post {
                always {
                    junit testResults: 'test-results/*.xml',
                          allowEmptyResults: true
                }
            }
        }
    }

    post {
        success {
            echo 'Checkout, builds and unit tests completed successfully.'
        }

        failure {
            echo 'Pipeline failed. Later stages were stopped.'
        }

        always {
            archiveArtifacts artifacts: 'test-results/*.xml',
                             allowEmptyArchive: true
        }
    }
}
