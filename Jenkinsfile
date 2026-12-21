pipeline {
    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
    }

    environment {
        REPOSITORY_URL = 'https://github.com/dawoodmughal01/csc418-lab-final.git'
        DOCKERHUB_USER = 'coderpromax'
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
                    docker build \
                      -t ${DOCKERHUB_USER}/csc418-frontend:${BUILD_NUMBER} \
                      -t ${DOCKERHUB_USER}/csc418-frontend:latest \
                      frontend

                    docker build \
                      -t ${DOCKERHUB_USER}/csc418-task-service:${BUILD_NUMBER} \
                      -t ${DOCKERHUB_USER}/csc418-task-service:latest \
                      task-service

                    docker build \
                      -t ${DOCKERHUB_USER}/csc418-stats-service:${BUILD_NUMBER} \
                      -t ${DOCKERHUB_USER}/csc418-stats-service:latest \
                      stats-service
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
                      ${DOCKERHUB_USER}/csc418-frontend:${BUILD_NUMBER} \
                      pytest -q --junitxml=/results/frontend.xml

                    docker run --rm \
                      -v "$WORKSPACE/test-results:/results" \
                      ${DOCKERHUB_USER}/csc418-task-service:${BUILD_NUMBER} \
                      pytest -q --junitxml=/results/task-service.xml

                    docker run --rm \
                      -v "$WORKSPACE/test-results:/results" \
                      ${DOCKERHUB_USER}/csc418-stats-service:${BUILD_NUMBER} \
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

        stage('Push Docker Images') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USERNAME',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        echo "$DOCKER_TOKEN" |
                          docker login -u "$DOCKER_USERNAME" --password-stdin

                        docker push ${DOCKERHUB_USER}/csc418-frontend:${BUILD_NUMBER}
                        docker push ${DOCKERHUB_USER}/csc418-frontend:latest

                        docker push ${DOCKERHUB_USER}/csc418-task-service:${BUILD_NUMBER}
                        docker push ${DOCKERHUB_USER}/csc418-task-service:latest

                        docker push ${DOCKERHUB_USER}/csc418-stats-service:${BUILD_NUMBER}
                        docker push ${DOCKERHUB_USER}/csc418-stats-service:latest

                        docker logout
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'Images built, tested and published successfully.'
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
