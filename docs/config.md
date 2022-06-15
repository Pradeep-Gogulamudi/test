
# Runbook for Updating configMaps for b2b

## Required tools

1.  Kubectl at the appropriate version (Currently v1.15)
2.  Kubeseal - [download](https://github.com/bitnami-labs/sealed-secrets/releases/download/v0.11.0/kubeseal-linux-amd64)
3.  (optional) Terragrunt

## Steps

Obtain the `.json` with appropriate values as intended.
Create kubernetes secret;

```kubectl create secret generic --namespace b2b ${MS_NAME} --dry-run --from-file=${JSON_FILE} -o yaml > ${MS_NAME}-cm-secret.yaml
```

Replacing MS_NAME appropriately (eg b2b-admin-portal) and JSON_FILE
as the name (eg test.json).

Obtain the certificate for encryption. This can be obtained in two ways;

## 1.  Access to the cluster

```kubectl get secret -n kube-system tf-sealed-secrets-key -o yaml```

## 2. Get the value tls.crt

```shell
echo -ne "${tls.crt}" | base64 -d > cert.pem
```

(via Terragrunt) in the infra-live directory

```shell
cd cts-managed/${ENVNAME}/shared/service/europe-west1/bootstrap
terragrunt output
```

## 3. get the output value from sealed_secrets_crt of cert_pem, save to cert.pem

Run kubeseal

```shell
kubeseal --format yaml --cert cert.pem < ${MS_NAME}-secret.yaml > ${MS_NAME}-cm-ss.yaml
```

Place this into the appropriate deployment folder, eg `live/mgmt/argocd/applications/${ENV}/${REGION}/b2b/deplyoment/config/`

Push to git and argoCD will kick in and sync, perform a rolling update for the pods to take the new config.

## Points of note

Nil
