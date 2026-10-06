#!/bin/bash
# The Default cloud environment's setup script (claude.ai/code → Default under
# the prompt box → Cloud → hover Default → gear → Setup script).
# Isaiah's skills + global rules for cloud sessions, from the public snapshot.
git clone -q --depth 1 https://github.com/BarkernotBob/claude-cloud-setup.git /opt/claude-cloud-setup \
  || git -C /opt/claude-cloud-setup pull -q --ff-only
bash /opt/claude-cloud-setup/cloud/apply.sh --setup || true
exit 0
