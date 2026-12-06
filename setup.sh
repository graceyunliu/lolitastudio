#!/bin/bash
# lolitagc: local project scaffold
mkdir -p lolitagc/{01-world-seeds,02-world-models,03-creative-hypotheses,04-experiments,05-artifacts,06-distribution,07-signals-learning}
cd lolitagc
touch 01-world-seeds/README.md 02-world-models/README.md 03-creative-hypotheses/README.md \
      04-experiments/README.md 05-artifacts/README.md 06-distribution/README.md 07-signals-learning/README.md
echo "lolitagc scaffold created at ./lolitagc"
