import { Animal } from "./animal";
import { Actions } from "./actions-interface";

export class Dog extends Animal implements Actions {
    constructor(name?: string, color?: string) {
        super(name, color);
    }

    public move(): void {
        console.log(`Dog is walking`);
    }
}