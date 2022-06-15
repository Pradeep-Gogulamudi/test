# Runbook for Creating a new site on webshops

## Required tools

-   Git
-   Some kind of code/text editor
-   Cloudflare access/ability to have DNS records changed for sites

## Background

Ingress is managed by traefik, and adding a new site involves the creation of two Traefik IngressRoutes (http and https) and a certificate for https. The certificate is handled
automatically by cert-manager for communication between cloudflare and the origin (the cluster hosting webshops). Firewall rules in cloudflare may by required to change to allow
the certificate (letsEncrypt) resolve.

## Steps

1.  Copy an existing ingress file within the appropriate env, for example `live/prod/europe-west1/ws/webshops/ingress/lv.yaml`
2.  Name this the appropriate resource (eg `countrycode.yaml`) and within the kustomization of the ingress folder (`live/prod/europe-west1/ws/webshops/ingress/kustomization.yaml`)
add a new line to the resources list referencing the new file.
3.  Update the new yaml file to change the country code in all appropriate places;
    -   name of both IngressRoutes
    -   url in routes->match->Host of both IngressRoutes
    -   secretName in the IngressRoute that uses the `websecure` entrypoint
    -   name of Certificate resource
    -   secretName of Certificate resource
    -   commonName and dnsNames of cert resource
4.  Push this to git, and let argoCD sync the new routes.
5.  Change the DNS to point at the traefik ingress IP. Other sites of that environment will use the same IP, this should be the IP. Alternatively, check with Stefan Zhelyazkov or
open a support ticket with CTS to find out.
6.  Check the DNS change has propagated, the certificate has resolved and the site is working.
7.  Once working, add a new uptime check in the stackdriver workspace. This should point at `/` on the new site, and follow the same naming convention as other SD uptime checks for
the webshops sites. Add the "webshops PD" communication channel to add it to the CTS alerting.
8.  Open a support ticket with CTS to inform of the new site, so that relevant CTS-Internal runbooks can be updated and check that it has been added appropriately to monitoring.
