from tep import run

if __name__ == '__main__':
    run({
        'path': ['order/test_order_create.py'],  # Run specific test file
        'report': 1  # Generate html report, 0: False, 1: True
    })
