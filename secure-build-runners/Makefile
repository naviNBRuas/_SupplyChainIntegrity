.PHONY: all build test clean

IMAGES := go node python

all: build test

build: $(addprefix build-,$(IMAGES))

build-%:
	docker build -f $*/Dockerfile -t secure-runner-$* .

test:
	@echo "Testing images..."
	@for img in $(IMAGES); do \
		echo "Testing secure-runner-$$img..."; \
		docker run --rm secure-runner-$$img git --version; \
		docker run --rm secure-runner-$$img id; \
	done

clean:
	@for img in $(IMAGES); do \
		docker rmi secure-runner-$$img || true; \
	done