import java.util*;
import java.util.Random;

public static void main StockDriver{
    Scanner scanner = new scanner;

//Getting user input for portfolio calculations
System.out.println("How many stocks do you want to create?");
Int stocks = scanner.nextInt;
//For each stock get user input
for (int stocks){
System.out.println("You entered: " + stocks);

System.out.println("You will now enter in the company symbol,
 name and their share quantity. The price will be randomly generated.");

System.out.println("Please enter the three character symbol: ")
Str symbol = scanner.nextStr;

System.out.println("Please enter the company name: ")
Str company = scanner.nextStr;

System.out.println("Please enter the total shares: ")
Int shares = scanner.nextInt;
}
public class Stocks{

//Randomly generates price from $1.00 to $120.00
     float price = "$" + (float) (Math.random(1.00) * 120.00); 

//Creates a total value from number of shares multiplied by random price
    float value = "$" + (shares * price);

//Prints out summary of user input from each stock
System.out.println("Listed below is your current portfolio: ")
for (int stocks){
System.out.println("Symbol: " symbol + "|" + "Company Name: " + company + "|" + "Price: " + price + "|" + "Total Shares: " + shares + "|" + "Total Value: " + value);
}
}
