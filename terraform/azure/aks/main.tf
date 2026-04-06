variable "cluster_name"       { default = "avanti-poc-aks" }
variable "location"           { default = "uksouth" }
variable "resource_group"     { default = "avanti-poc-rg" }
variable "kubernetes_version" { default = "1.29" }
variable "node_count"         { default = 2 }
variable "vm_size"            { default = "Standard_D2s_v3" }
variable "environment"        { default = "dev" }

resource "azurerm_resource_group" "main" {
  name     = var.resource_group
  location = var.location
  tags     = { Project = "avanti-poc", Env = var.environment }
}

resource "azurerm_kubernetes_cluster" "main" {
  name                = "${var.cluster_name}-${var.environment}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  dns_prefix          = "${var.cluster_name}-${var.environment}"
  kubernetes_version  = var.kubernetes_version

  default_node_pool {
    name       = "default"
    node_count = var.node_count
    vm_size    = var.vm_size
  }

  identity { type = "SystemAssigned" }

  tags = { Project = "avanti-poc", Env = var.environment }
}

output "cluster_name"      { value = azurerm_kubernetes_cluster.main.name }
output "kube_config"       { value = azurerm_kubernetes_cluster.main.kube_config_raw; sensitive = true }
output "cluster_fqdn"      { value = azurerm_kubernetes_cluster.main.fqdn }
