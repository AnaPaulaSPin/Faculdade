import { Animal } from "./animal";
import { Actions } from "./actions-interface";


export class Bird extends Animal implements Actions{
    constructor (name?: string, color?: string){
        super(name,color);
    }

    public move(): void {
        console.log("Bird is flying");
    }
}