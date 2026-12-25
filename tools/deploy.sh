#!/bin/bash
# Безопасная заливка: при конфликте слияния останавливается и ничего не отправляет
set -e
cd /home/claude/raptorai-site
git fetch -q origin
if ! git merge -q --no-edit origin/master; then git merge --abort; echo "КОНФЛИКТ: заливка остановлена"; exit 1; fi
if grep -rlq '^<<<<<<<\|^>>>>>>>' public queue tools; then echo "МАРКЕРЫ КОНФЛИКТА: заливка остановлена"; exit 1; fi
git push origin seo2:master
sleep 8
id=$(gh run list -R Raiym11/raptorai-site -L 1 --json databaseId -q '.[0].databaseId')
gh run watch $id -R Raiym11/raptorai-site --exit-status | tail -2
