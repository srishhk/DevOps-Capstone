# Least-privilege CI/CD secret policy for MediTrack
path "secret/data/capstone-meenakshi/meditrack" {
  capabilities = ["read"]
}
path "secret/metadata/capstone-meenakshi/meditrack" {
  capabilities = ["read"]
}
