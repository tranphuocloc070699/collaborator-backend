#!/bin/bash

# Script để chạy test trên cả SQLite và MySQL

echo "=== CHẠY TEST TRÊN CẢ HAI DATABASE ==="

# Chạy trên SQLite trước
echo "1. Chạy test trên SQLite..."
./run_tests_sqlite.sh
SQLITE_RESULT=$?

echo ""
echo "2. Chạy test trên MySQL..."
./run_tests_mysql.sh
MYSQL_RESULT=$?

echo ""
echo "=== KẾT QUẢ ==="
echo "SQLite: $([ $SQLITE_RESULT -eq 0 ] && echo 'PASS' || echo 'FAIL')"
echo "MySQL:  $([ $MYSQL_RESULT -eq 0 ] && echo 'PASS' || echo 'FAIL')"

# Trả về exit code 0 nếu cả hai pass, 1 nếu có ít nhất một fail
if [ $SQLITE_RESULT -eq 0 ] && [ $MYSQL_RESULT -eq 0 ]; then
    exit 0
else
    exit 1
fi