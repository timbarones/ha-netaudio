FROM s00pcan/netaudio:latest
USER root
COPY run.sh /ha-run.sh
COPY ingress.py /ha-ingress.py
RUN chmod 755 /ha-run.sh
ENTRYPOINT ["/ha-run.sh"]
CMD []
