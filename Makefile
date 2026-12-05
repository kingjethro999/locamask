.PHONY: test check install-hooks clean serve-demo
test:
	python3 -m unittest discover -s tests -v
check: test
	python3 -m compileall -q locamask scripts tests
	python3 scripts/bump_version.py --check
install-hooks:
	./scripts/install-hooks.sh
serve-demo:
	python3 -m locamask serve --port 8765
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
