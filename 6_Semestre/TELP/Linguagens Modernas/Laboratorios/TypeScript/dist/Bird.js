"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.Bird = void 0;
const animal_1 = require("./animal");
class Bird extends animal_1.Animal {
    constructor(name, color) {
        super(name, color);
    }
    move() {
        console.log("Bird is flying");
    }
}
exports.Bird = Bird;
//# sourceMappingURL=Bird.js.map