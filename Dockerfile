FROM debian:stable

###
# install dependencies
RUN apt update
RUN apt install --no-install-recommends --assume-yes \
    locales \
    gettext \
    man-db \
    psmisc \
    procps \
    nano \
    tree \
    ncal \
    x11-apps
RUN apt clean
RUN rm -rf /var/lib/apt/lists/*

###
# install locales and set default
RUN sed -i 's/^# *\(en_US.UTF-8\)/\1/' /etc/locale.gen
RUN sed -i 's/^# *\(fr_FR.UTF-8\)/\1/' /etc/locale.gen
RUN sed -i 's/^# *\(it_IT.UTF-8\)/\1/' /etc/locale.gen
RUN sed -i 's/^# *\(fa_IR.UTF-8\)/\1/' /etc/locale.gen
RUN locale-gen
RUN update-locale LANG=en_US.UTF-8
ENV LANG en_US.UTF-8

###
# set user and group
ARG user=gsh-user
ARG group=gsh-user
ARG uid=1000
ARG gid=1000
RUN groupadd -g ${gid} ${group}
RUN useradd -u ${uid} -g ${group} -s /bin/sh -m ${user} # <--- the '-m' create a user home directory

###
# switch to user
USER ${uid}:${gid}
WORKDIR /home/${user}


### use the latest github version (Persian build, language locked to fa)
ADD --chown=gsh-user:gsh-user https://github.com/thesaikopasu/game-shell-fa/releases/download/latest/gameshell-fa.sh gameshell-fa.sh

### if you prefer to use a local customized version, build one first:
###   ./utils/gameshell_archive.sh -at -L 'en*,fa' -N dist/gameshell-fa
### then comment the preceeding ADD ... line and uncomment the next one
### (NOTE that you need to have generated a "dist/gameshell-fa.sh" file with
###  GSH_ROOT/utils/gameshell_archive.sh)
# COPY --chown=gsh-user:gsh-user dist/gameshell-fa.sh gameshell-fa.sh

ENTRYPOINT ["bash", "./gameshell-fa.sh"]
