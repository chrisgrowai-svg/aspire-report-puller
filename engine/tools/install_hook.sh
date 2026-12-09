#!/bin/sh
# Run once after cloning: blocks commits that contain tenant/deal data.
cd "$(git rev-parse --show-toplevel)" || exit 1
printf '#!/bin/sh\npython3 engine/tools/check_no_sensitive.py\n' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
echo "Pre-commit check installed."
