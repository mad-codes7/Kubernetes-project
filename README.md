# Exam Portal — DevOps
A timed mock exam with autosave, PostgreSQL persistence, idempotent submission, Docker, Kubernetes, GitHub Actions and k6. Demo only: anonymous UUID attempts and development credentials, not production authentication.

## Docker
Install Docker Desktop and start it. Run:
```sh
docker compose up -d --build
docker compose ps
docker images exam-portal-api
```
Open http://localhost:8000. Run `python tests/smoke.py` then `docker compose down` before Kubernetes.

## Kubernetes (Minikube, Docker driver)
```sh
minikube start --driver=docker
docker build -t exam-portal:v1 .
docker build --build-arg APP_VERSION=v2 -t exam-portal:v2 .
minikube image load exam-portal:v1
minikube image load exam-portal:v2
kubectl apply -f k8s/all.yaml
kubectl rollout status statefulset/exam-db
kubectl rollout status deployment/exam-api
kubectl get pods,svc
minikube service exam-api --url
```
Keep the service tunnel running, open its URL in a browser. On Windows use another terminal for kubectl. For a stable local URL alternatively use `kubectl port-forward service/exam-api 8000:8000`; restart port-forward if its selected pod dies.

## Faculty demo
Start an attempt and save an answer. In a second terminal:
```sh
kubectl scale deployment/exam-api --replicas=4
kubectl rollout status deployment/exam-api
kubectl get pods -l app=exam-api
kubectl delete pod <one-api-pod-name>
kubectl get pods -l app=exam-api -w
```
Refresh the browser: saved answers remain in PostgreSQL. Ctrl+C stops the watch.
```sh
kubectl set image deployment/exam-api api=exam-portal:v2
kubectl rollout status deployment/exam-api
kubectl rollout undo deployment/exam-api
kubectl rollout status deployment/exam-api
```
Refresh after each rollout to see release and pod in the footer. Submit after v2 rollout before undo to demonstrate continuity. Test a new attempt after rollback.

## Load testing
Install k6, use a stable service URL and run `k6 run -e BASE_URL=http://localhost:8000 load/exam.js` with 2 replicas, then 4. Compare actual http_reqs/s, p95 and http_req_failed; no assumed performance improvement. This script exercises repeated start/save/submit cycles rather than synchronized deadline bursts.

## CI/CD
GitHub Actions builds and runs smoke tests on each push/PR, then publishes the tested SHA-tagged Docker image as a downloadable workflow artifact. Download and extract the artifact, then run `docker load -i exam-portal.tar.gz`. Local cluster deployment is manual. GHCR publishing requires registry permission and is not enabled in this workflow.
