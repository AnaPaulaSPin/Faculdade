"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.Dog = void 0;
const animal_1 = require("./animal");
class Dog extends animal_1.Animal {
    constructor(name, color) {
        super(name, color);
    }
    move() {
        console.log(`Dog is walking`);
    }
}
exports.Dog = Dog;
//# sourceMappingURL=dog.js.map