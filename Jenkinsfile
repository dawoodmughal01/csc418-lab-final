pipeline {
    agent any

    options {
        timestamps()
        skipDefaultCheckout(true)
    }

    environment {
        REPOSITORY_URL = 'https://github.com/dawoodmughal01/csc418-lab-final.git'
        DOCKERHUB_USER = 'coderpromax'
        KUBECONFIG = '/var/lib/jenkins/.kube/config'
        K8S_NAMESPACE = 'csc418-final'
    }

    stages {
        stage('Code Fetch') {
            steps {
                deleteDir()

                git branch: 'main',
                    url: "${REPOSITORY_URL}"

                sh '''
                    echo "Repository: $REPOSITORY_URL"
                    echo "Branch: $(git branch --show-current)"
                    echo "Commit: $(git log -1 --oneline)"
                    git status --short
                '''
            }
        }

        stage('Build Microservices') {
            steps {
                sh '''
                    docker build \
                      -t ${DOCKERHUB_USER}/csc418-frontend:${BUILD_NUMBER} \
                      -t ${DOCKERHUB_USER}/csc418-frontend:latest frontend

                    docker build \
                      -t ${DOCKERHUB_USER}/csc418-task-service:${BUILD_NUMBER} \
                      -t ${DOCKERHUB_USER}/csc418-task-service:latest task-service

                    docker build \
                      -t ${DOCKERHUB_USER}/csc418-stats-service:${BUILD_NUMBER} \
                      -t ${DOCKERHUB_USER}/csc418-stats-service:latest stats-service
                '''
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    rm -rf test-results selenium-screenshots
                    mkdir -p test-results selenium-screenshots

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

        stage('Kubernetes Deployment') {
            steps {
                sh '''
                    kubectl apply -f k8s/application.yaml

                    kubectl set image deployment/frontend \
                      frontend=${DOCKERHUB_USER}/csc418-frontend:${BUILD_NUMBER} \
                      -n ${K8S_NAMESPACE}

                    kubectl set image deployment/task-service \
                      task-service=${DOCKERHUB_USER}/csc418-task-service:${BUILD_NUMBER} \
                      -n ${K8S_NAMESPACE}

                    kubectl set image deployment/stats-service \
                      stats-service=${DOCKERHUB_USER}/csc418-stats-service:${BUILD_NUMBER} \
                      -n ${K8S_NAMESPACE}

                    kubectl rollout status deployment/database \
                      -n ${K8S_NAMESPACE} --timeout=180s

                    kubectl rollout status deployment/task-service \
                      -n ${K8S_NAMESPACE} --timeout=180s

                    kubectl rollout status deployment/stats-service \
                      -n ${K8S_NAMESPACE} --timeout=180s

                    kubectl rollout status deployment/frontend \
                      -n ${K8S_NAMESPACE} --timeout=180s

                    kubectl get deployments,pods,services,hpa,pvc \
                      -n ${K8S_NAMESPACE}
                '''
            }
        }

        stage('Selenium Functional Test') {
            steps {
                sh '''
                    pkill -f "kubectl port-forward.*18081" || true

                    nohup kubectl port-forward \
                      -n ${K8S_NAMESPACE} \
                      service/frontend 18081:5000 \
                      > /tmp/csc418-functional-port.log 2>&1 &

                    sleep 5
                    curl -f http://127.0.0.1:18081/health

                    docker rm -f selenium-final 2>/dev/null || true

                    docker run -d \
                      --name selenium-final \
                      --network host \
                      --shm-size=2g \
                      selenium/standalone-chrome:latest

                    for attempt in $(seq 1 30); do
                      if curl -s http://127.0.0.1:4444/status |
                        grep -q '"ready": true'; then
                        break
                      fi
                      sleep 2
                    done

                    docker run --rm \
                      --network host \
                      --user "$(id -u):$(id -g)" \
                      -e HOME=/tmp \
                      -e APP_URL=http://127.0.0.1:18081 \
                      -e SELENIUM_URL=http://127.0.0.1:4444/wd/hub \
                      -v "$WORKSPACE:/project" \
                      -w /project \
                      python:3.12-slim \
                      sh -c '
                        python -m venv /tmp/testenv &&
                        /tmp/testenv/bin/pip install -q selenium pytest &&
                        /tmp/testenv/bin/pytest -q \
                          tests/functional/test_ui.py \
                          --junitxml=test-results/functional.xml
                      '
                '''
            }

            post {
                always {
                    sh '''
                        docker rm -f selenium-final 2>/dev/null || true
                        pkill -f "kubectl port-forward.*18081" || true
                    '''

                    junit testResults: 'test-results/functional.xml',
                          allowEmptyResults: true

                    archiveArtifacts artifacts: 'selenium-screenshots/*',
                                     allowEmptyArchive: true
                }
            }
        }
    }

    post {
        success {
            echo 'Complete CI/CD pipeline executed successfully.'
        }

        failure {
            echo 'Pipeline failed. Check the failed stage and console output.'
        }

        always {
            archiveArtifacts artifacts: 'test-results/*.xml',
                             allowEmptyArchive: true
        }
    }
}
