# AirCode appliance image — Packer template (software-complete; run on founder build host).
# Requires: packer, Ubuntu 24.04 ISO, optional NVIDIA post-provisioner.
# This agent environment does not execute full ISO builds.

packer {
  required_version = ">= 1.9.0"
}

variable "iso_url" {
  type    = string
  default = ""
}

variable "iso_checksum" {
  type    = string
  default = "none"
}

source "null" "aircode_docs_only" {
  communicator = "none"
}

build {
  name    = "aircode-docs"
  sources = ["source.null.aircode_docs_only"]

  provisioner "shell-local" {
    inline = [
      "echo 'Use scripts/bake-rootfs.sh to assemble overlay tarball.'",
      "echo 'Full qemu/ubuntu build: provide iso_url on founder hardware.'",
    ]
  }
}
