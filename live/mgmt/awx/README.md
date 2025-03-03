## Overview
AWX is a web-based interface for Ansible that helps in managing automation tasks. This document outlines all the critical components of the AWX application, including deployment, database, associated services and monitoring.


## Coordinates

* URL: https://awx.vidaxl.beer
* ArgoCD: https://argocd.vidaxl.beer/applications/awx
* Database: postgresql `vdxl-mgmt-awx` in google project `vdxl-mgmt-01` ([URL](https://console.cloud.google.com/sql/instances/vdxl-mgmt-awx/overview?inv=1&invt=AbrDWg&project=vdxl-mgmt-01))


## Architecture

AWX is maintained via AWX-Operator, which spawns two deployments: `awx-web` and `awx-task`. The `awx-web` deployment manages the UI side of things, while `awx-task` provides an execution environment and task queue for jobs.

The configuration of the operator can be found in [live/mgmt/awx/awx-instance.yaml](https://github.com/Cloud-Technology-Solutions/vidaxl-k8s/blob/master/live/mgmt/awx/awx-instance.yaml)

Other operator docs can be seen at: https://ansible.readthedocs.io/projects/awx-operator/en/latest/

AWX operator and its resources is deployed on a dedicated nodegroup `awx` in the same clusrer.

The database is external (`vdxl-mgmt-awx`) and accessible by AWX via Google's [CloudSQL Auth Proxy](https://cloud.google.com/sql/docs/mysql/sql-proxy) which is installed in the same k8s namespace and accessed via a k8s service.

## Source code

* module: https://github.com/Cloud-Technology-Solutions/vidaxl-k8s/tree/master/modules/awx
* live: https://github.com/Cloud-Technology-Solutions/vidaxl-k8s/tree/master/live/awx

The entry point of the Kustomize is [kustomization.yaml](https://github.com/Cloud-Technology-Solutions/vidaxl-k8s/blob/master/live/mgmt/awx/kustomization.yaml) in `live/mgmt/awx`.


## Secrets

AWX credentials and other secrets are pulled from Google Secret Store via `ExternalSecret` operators.


| **ExternalSecret Name**               | **Kubernetes Secret Name**     | **Google Secret Store Secret Name** |
|---------------------------------------|--------------------------------|-------------------------------------|
| `awx-admin-password`                  | `awx-admin-password`           | `awx-user-password`                 |
| `awx-application-credentials`         | `awx-application-credentials`  | `awx-credentials-py`                |
| `awx-db-credentials`                  | `awx-db-credentials`           | `awx-db-name`, `awx-db-user`,       |
|                                       |                                | `awx-db-password`, `awx-db-port`,   |
|                                       |                                | `awx-db-host`                       |
| `awx-secret-key`                      | `awx-secret-key`               | `awx-secret-key`                    |


The secret key is a key with which all passwords are encrypted with by AWX.


## AWX releases

See: https://github.com/ansible/awx/releases

## Maintenance and upgrades

For upgrading, see: https://github.com/ansible/awx-operator/blob/devel/docs/upgrade/upgrading.md

### Monitoring

* GKE dashboard: https://console.cloud.google.com/monitoring/dashboards/integration/gke.gke-compute-resources-cluster-view;filters=var:project_id,val:vdxl-mgmt-01%2Bvar:location,val:europe-west1%2Bvar:cluster_name,val:mgmt-cluster;duration=PT1H?inv=1&invt=AbrDig&project=vdxl-mgmt-01&pageState=(%22eventTypes%22:(%22selected%22:%5B%22CLOUD_ALERTING_ALERT%22,%22GKE_WORKLOAD_DEPLOYMENT%22%5D))
* GKE compute resources dashboard: https://console.cloud.google.com/monitoring/dashboards/integration/gke.gke-compute-resources-node-view;filters=var:project_id,val:vdxl-mgmt-01%2Bvar:location,val:europe-west1%2Bvar:cluster_name,val:mgmt-cluster;duration=PT1H?inv=1&invt=AbrDig&project=vdxl-mgmt-01&pageState=(%22eventTypes%22:(%22selected%22:%5B%22GKE_WORKLOAD_DEPLOYMENT%22,%22CLOUD_ALERTING_ALERT%22%5D))
* Google Cloud logs from GKE: https://console.cloud.google.com/monitoring/dashboards/resourceList/kubernetes?inv=1&invt=AbrDig&project=vdxl-mgmt-01&pageState=(%22interval%22:(),%22filter%22:(%22cF%22:(%22pN%22:%22projects%2Fvdxl-mgmt-01%22,%22l%22:%22europe-west1%22,%22n%22:%22mgmt-cluster%22)))

### Logs

Can be obtained from `k8s` via:

#### `awx-web`

Main `awx-web` logs (container `awx-web`)

```
kubectl logs deployments/awx-web -c awx-web
```

`awx-web` syslog logs

```
kubectl logs deployments/awx-web -c awx-rsyslog
```

`awx-web` redis logs

```
kubectl logs deployments/awx-web -c redis
```

#### `awx-task`

Main `awx-task` logs (container `awx-task`)

```
kubectl logs deployments/awx-task -c awx-task
```

`awx-task` execution environment (container `awx-ee`)

```
kubectl logs deployments/awx-task -c awx-ee
```

`awx-task` syslog logs

```
kubectl logs deployments/awx-task -c awx-rsyslog
```

`awx-task` redis logs

```
kubectl logs deployments/awx-task -c redis
```

#### `awx-operator-controller-manager`

This is the controller that spawns and modifies the AWX instance.

```
kubectl logs deployments/awx-operator-controller-manager -c awx-manager
```

#### `cloud-sql-proxy`

This is the deployment and service for interfacing with the database:

```
kubectl logs deployment/cloud-sql-proxy
```


You can also connect to the database via cloud-sql-proxy:

```
kubectl port-forward service/cloud-sql-proxy 5432:5432
```

## Official docs

* AWX: https://ansible.readthedocs.io/projects/awx/en/latest/
* AWX Operator: https://ansible.readthedocs.io/projects/awx-operator/en/latest/
* Ansible Tower: https://docs.ansible.com/ansible-tower/
* Ansible: https://docs.ansible.com/
