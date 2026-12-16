{{/* Name of the Secret that holds the MySQL passwords and the Flask session key. */}}
{{- define "flaskops.dbSecretName" -}}
{{- .Values.mysql.existingSecret | default (printf "%s-secrets" .Release.Name) -}}
{{- end -}}
