CC = cc
CFLAGS = -O0
DEPS = main.c unused.h config.h

app: main.o
	$(CC) main.o -o app

main.o: $(DEPS)
	$(CC) $(CFLAGS) -c main.c -o main.o

.PHONY: clean
clean:
	rm -f main.o app

