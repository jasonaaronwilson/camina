PREFIX ?= /usr/local
BINDIR ?= $(PREFIX)/bin
BLOOD ?= blood
INSTALL ?= install

BIN := camina
ENTRY := camina.main
SOURCES := $(wildcard *.blood) package.lock

.PHONY: all check test install uninstall clean

all: $(BIN)

$(BIN): $(SOURCES)
	$(BLOOD) build $(ENTRY) -o $(BIN)

check:
	$(BLOOD) check

test:
	$(BLOOD) test

install: all
	$(INSTALL) -d $(DESTDIR)$(BINDIR)
	$(INSTALL) -m 0755 $(BIN) $(DESTDIR)$(BINDIR)/$(BIN)

uninstall:
	rm -f $(DESTDIR)$(BINDIR)/$(BIN)

clean:
	rm -f $(BIN)

how-big:
	@find . -name "*.blood" | xargs wc --lines
