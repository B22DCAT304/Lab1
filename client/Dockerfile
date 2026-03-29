ARG registry
FROM $registry/labtainer.base2

RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y \
        python3 \
        python3-pip \
        sox \
        nano \
        vim \
        file \
        sudo && \
    rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir numpy

RUN id -u student >/dev/null 2>&1 || useradd -ms /bin/bash student
RUN usermod -aG sudo student && echo 'student ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/student && chmod 440 /etc/sudoers.d/student

RUN mkdir -p /home/student/.local/bin \
    /home/student/.local/result \
    /home/student/.config \
    /lab

COPY _bin/make_cover.py /lab/make_cover.py
COPY _bin/embed.py /lab/embed.py
COPY _bin/send_files.py /lab/send_files.py
COPY _bin/run_make_cover.sh /lab/run_make_cover.sh
COPY _bin/run_embed.sh /lab/run_embed.sh
COPY _bin/run_send.sh /lab/run_send.sh
COPY _bin/key.txt /lab/key.txt
COPY _bin/secret.txt /lab/secret.txt

RUN chmod +x \
    /lab/make_cover.py \
    /lab/embed.py \
    /lab/send_files.py \
    /lab/run_make_cover.sh \
    /lab/run_embed.sh \
    /lab/run_send.sh && \
    cp /lab/make_cover.py /home/student/.local/bin/make_cover.py && \
    cp /lab/embed.py /home/student/.local/bin/embed.py && \
    cp /lab/send_files.py /home/student/.local/bin/send_files.py && \
    cp /lab/run_make_cover.sh /home/student/.local/bin/run_make_cover.sh && \
    cp /lab/run_embed.sh /home/student/.local/bin/run_embed.sh && \
    cp /lab/run_send.sh /home/student/.local/bin/run_send.sh && \
    cp /lab/key.txt /home/student/key.txt && \
    cp /lab/secret.txt /home/student/secret.txt && \
    chown -R root:root /lab && \
    chown -R student:student /home/student

WORKDIR /home/student
ENV HOME=/home/student
USER student

CMD ["/bin/bash"]
