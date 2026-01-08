#!/usr/bin/env bash
set -euo pipefail

kubectl apply -f k8s/gateway
kubectl apply -f k8s/nlp
kubectl apply -f k8s/vision
kubectl apply -f k8s/reco
