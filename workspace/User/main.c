#include "stm32f10x.h"                  // Device header

int main(void){
	volatile uint32_t pred;
	while(1){
		// null loop
		pred = SystemCoreClock;
		pred += 1;
	}
}

