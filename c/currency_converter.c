/*
 * Currency Converter — original academic C project.
 * Retains the original three options and fixed rates; input parsing has been
 * hardened to reject malformed values and exit cleanly at end of input.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <errno.h>
#include <math.h>

#define USD_TO_INR_RATE 83.00
#define EUR_TO_INR_RATE 90.00
#define MAX_AMOUNT 1000000000000.0

/* 1 = line read, 0 = EOF, -1 = overly long line. */
static int read_line(char *buf, size_t capacity) {
    if (!fgets(buf, (int)capacity, stdin)) return 0;
    if (!strchr(buf, '\n') && !feof(stdin)) {
        int c;
        while ((c = getchar()) != '\n' && c != EOF) {}
        return -1;
    }
    return 1;
}

static int at_end(const char *s) {
    while (isspace((unsigned char)*s)) ++s;
    return *s == '\0';
}

int main(void) {
    char input[128];
    printf("Educational fixed exchange rates (not current market rates).\n");
    while (1) {
        printf("\n************************************************\n");
        printf("         Currency Converter\n");
        printf("************************************************\n");
        printf("1. USD (US Dollar) to INR (Indian Rupee)\n");
        printf("2. EUR (Euro) to INR (Indian Rupee)\n");
        printf("3. INR (Indian Rupee) to USD (US Dollar)\n");
        printf("4. Exit Program\n");
        printf("************************************************\n");
        printf("Enter your choice (1-4): ");
        fflush(stdout);

        int status = read_line(input, sizeof input);
        if (status == 0) break;
        char *end;
        errno = 0;
        long choice = status == 1 ? strtol(input, &end, 10) : 0;
        if (status != 1 || errno || end == input || !at_end(end) ||
            choice < 1 || choice > 4) {
            puts("Invalid choice. Please select an option between 1 and 4.");
            continue;
        }
        if (choice == 4) break;

        const char *from = choice == 1 ? "USD" : choice == 2 ? "EUR" : "INR";
        const char *to = choice == 3 ? "USD" : "INR";
        printf("\n--- %s to %s Conversion ---\n", from, to);
        printf("Enter amount in %s: ", from);
        fflush(stdout);
        status = read_line(input, sizeof input);
        if (status == 0) break;
        errno = 0;
        double amount = status == 1 ? strtod(input, &end) : 0.0;
        if (status != 1 || errno || end == input || !at_end(end) ||
            !isfinite(amount) || amount < 0 || amount > MAX_AMOUNT) {
            puts("Invalid amount. Enter a finite number from 0 to 1000000000000.");
            continue;
        }

        double converted_amount = 0.0;
        switch (choice) {
            case 1: converted_amount = amount * USD_TO_INR_RATE; break;
            case 2: converted_amount = amount * EUR_TO_INR_RATE; break;
            case 3: converted_amount = amount / USD_TO_INR_RATE; break;
        }
        printf("%.2f %s is equal to %.2f %s.\n", amount, from, converted_amount, to);
    }
    puts("Thank you for using the Currency Converter. Goodbye!");
    return 0;
}
