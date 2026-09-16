package com.mecaniqa;

public class Application {

    public static void main(String[] args) {
        System.out.println("MecaniQA API iniciada!");
        
        while (true) {
            try {
                Thread.sleep(10000);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                break;
            }
        }
    }
}