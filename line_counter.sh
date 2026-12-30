#!/usr/bin/env bash

git ls-files -z --cached --others --exclude-standard -- '*.py' |
    xargs -0 cat | wc -l