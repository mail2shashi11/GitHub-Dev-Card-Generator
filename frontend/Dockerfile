FROM nginx:alpine

# Copy the frontend file
COPY index.html /usr/share/nginx/html/index.html.template
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Empty means the browser calls the same frontend origin; nginx proxies to the backend service.
ENV BACKEND_URL=

EXPOSE 80

CMD ["/bin/sh", "-c", "envsubst '$BACKEND_URL' < /usr/share/nginx/html/index.html.template > /usr/share/nginx/html/index.html && nginx -g 'daemon off;'"]
