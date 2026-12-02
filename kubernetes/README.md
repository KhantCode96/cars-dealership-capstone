# Deployment

## IBM Cloud Code Engine

Select an existing Code Engine project with permission to build and deploy an application. Run this in an authenticated IBM Cloud CLI session:

```sh
ibmcloud ce application create --name cars-dealership --build-source https://github.com/KhantCode96/cars-dealership-capstone --build-strategy dockerfile --port 8080 --min-scale 1 --max-scale 1
ibmcloud ce application get --name cars-dealership
```

Set `DJANGO_SECRET_KEY` through a Code Engine secret if sessions must survive revision restarts. The standalone container uses SQLite on its writable filesystem. Its user accounts and posted reviews are temporary and may be lost if Code Engine replaces the container. To retain reviews across revisions, supply a persistent dealership service with `DEALER_SERVICE_URL`. Keep the public course demo free of sensitive information.

## Kubernetes

Build the root Dockerfile, publish the image to a registry the cluster can read, and update the image and hostname in `deployment.yaml`. Provision the named Django secret with a unique `DJANGO_SECRET_KEY`. Apply the manifest and configure an HTTPS ingress for the service according to the cluster's ingress controller. SQLite data is stored on the named volume claim and the deployment runs one replica to avoid concurrent access across pods.
