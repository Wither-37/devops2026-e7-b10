CC = cc
CFLAGS = -O0
HEADERS = unused.h config.h

app: main.o
	$(CC) main.o -o app

main.o: main.c $(HEADERS)
	$(CC) $(CFLAGS) -c main.c -o main.o

.PHONY: clean
clean:
	rm -f main.o app

