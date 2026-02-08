# Data Model: Kubernetes Deployment for Todo Chatbot

## Application Pods
- **Name**: Application Pods
- **Fields**:
  - replicas (integer, default: 2)
  - resource_limits (object with memory and cpu)
  - image_reference (string)
  - health_checks (object with liveness and readiness probes)
- **Relationships**: Belongs to Kubernetes cluster
- **Validation rules**: Replicas must be >= 2 for high availability
- **State transitions**: Pending → Running → Terminated

## Services
- **Name**: Kubernetes Services
- **Fields**:
  - service_type (string, e.g., ClusterIP, NodePort)
  - port_configurations (object with ports and protocols)
  - internal_dns_name (string)
  - external_access (boolean)
- **Relationships**: Connects Application Pods internally and externally
- **Validation rules**: Internal DNS names must follow Kubernetes naming conventions
- **State transitions**: Created → Active → Deleted

## Persistent Volume
- **Name**: Persistent Volume Claim
- **Fields**:
  - storage_size (string, e.g., "1Gi")
  - storage_class (string)
  - access_modes (array of strings)
  - volume_mount_path (string)
- **Relationships**: Attached to Database Pod
- **Validation rules**: Size must be sufficient for application data growth
- **State transitions**: Pending → Bound → Lost

## Configuration
- **Name**: ConfigMaps and Secrets
- **Fields**:
  - config_key (string)
  - config_value (string or encrypted for secrets)
  - namespace (string)
  - mount_path (string)
- **Relationships**: Referenced by Application Pods
- **Validation rules**: Secrets must not be stored in ConfigMaps
- **State transitions**: Created → Mounted → Updated/Deleted

## Deployment Objects
- **Name**: Kubernetes Deployments
- **Fields**:
  - deployment_name (string)
  - container_images (array of strings)
  - replica_count (integer)
  - environment_variables (object)
  - volume_mounts (array of objects)
- **Relationships**: Manages Application Pods
- **Validation rules**: Replica count must match requirements (>= 2)
- **State transitions**: Created → Active → Scaling → Terminated

## Network Policies
- **Name**: Kubernetes Network Policies
- **Fields**:
  - policy_name (string)
  - ingress_rules (array of objects)
  - egress_rules (array of objects)
  - selector_labels (object)
- **Relationships**: Applied to Services and Pods
- **Validation rules**: Must allow required inter-service communication
- **State transitions**: Created → Active → Updated → Deleted