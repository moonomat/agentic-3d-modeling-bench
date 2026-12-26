# three.js installed with npm in the workspace template
FROM agentic3d-base

ARG THREE=0.187.0

RUN npm init -y > /dev/null && npm install --save-exact three@${THREE} && npm cache clean --force
USER root
RUN echo "three ${THREE}" >> /etc/bench/versions
USER node
