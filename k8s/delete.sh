#!/usr/bin/env bash
set -euo pipefail

kubectl delete -f k8s/gateway
kubectl delete -f k8s/nlp
kubectl delete -f k8s/vision
kubectl delete -f k8s/reco
