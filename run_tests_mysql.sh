#!/bin/bash

# Script để chạy test trên MySQL
# Đảm bảo MySQL server đang chạy và database test_collaborator tồn tại

echo "=== CHẠY TEST TRÊN MYSQL ==="

# Chạy test với MySQL
poetry run pytest tests/ -v --tb=short -x

echo "=== HOÀN TẤT TEST MYSQL ==="