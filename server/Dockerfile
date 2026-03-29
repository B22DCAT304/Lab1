ARG registry
FROM $registry/labtainer.base2

RUN apt-get update && \
    DEBIAN_FRONTEND=noninteractive apt-get install -y \
        python3 \
        python3-pip \
        sox \
        nano \
        vim \
        sudo && \
    rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir numpy

RUN id -u student >/dev/null 2>&1 || useradd -ms /bin/bash student
RUN usermod -aG sudo student && echo 'student ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/student && chmod 440 /etc/sudoers.d/student

RUN mkdir -p /home/student/.local/bin \
    /home/student/.local/result \
    /home/student/.config \
    /home/student/inbox \
    /lab

COPY _bin/extract.py /lab/extract.py
COPY _bin/recv_files.py /lab/recv_files.py
COPY _bin/extract_from_inbox.sh /lab/extract_from_inbox.sh
COPY _bin/key.txt /lab/key.txt

RUN chmod +x \
    /lab/extract.py \
    /lab/recv_files.py \
    /lab/extract_from_inbox.sh && \
    cp /lab/extract.py /home/student/.local/bin/extract.py && \
    cp /lab/recv_files.py /home/student/.local/bin/recv_files.py && \
    cp /lab/extract_from_inbox.sh /home/student/.local/bin/extract_from_inbox.sh && \
    cp /lab/key.txt /home/student/key.txt && \
    chown -R root:root /lab && \
    chown -R student:student /home/student

WORKDIR /home/student
ENV HOME=/home/student
USER student

CMD ["/bin/bash", "-lc", "python3 /home/student/.local/bin/recv_files.py --host 0.0.0.0 --port 5001 --dest /home/student/inbox > /home/student/recv.log 2>&1 & exec /bin/bash"]
