import java.util.*;

public class Fraction extends Fraction_Maker{
	
	Fraction fraction1 = new Fraction();

	public static void main(String[] args) {
		// TODO Auto-generated method stub
		Scanner scanner = new Scanner(System.in);
		int num1 = 0;
		int num2 = 0;
		int denom1 = 0;
		int denom2 = 0;
		
		//Print out First Fraction
		try {
			System.out.println("Enter Numerator 1 >>> ");
			num1 = scanner.nextInt();
			
			System.out.println("Enter Denominator 1 >>> ");
			denom1 = scanner.nextInt();
			int result1 = num1 / denom1;
			System.out.println("Your first fraction is " + num1 + " / " + denom1);
		}
		//First Fraction Error Catching
		catch(ArithmeticException ae) {
			System.out.println("Cannot divide by 0.");
			System.out.println(ae.getMessage());
			System.exit(1);
		}
		catch(InputMismatchException input) {
			System.out.println("Incorrect data entry - integer expected");
			System.out.println(input.getMessage());
			System.exit(1);
		}
		
		//Print out Second Fraction
		try {
			System.out.println("Enter Numerator 2 >>> ");
			num2 = scanner.nextInt();
			
			System.out.println("Enter Denominator 2 >>> ");
			denom2 = scanner.nextInt();
			int result2 = num2 / denom2;
			System.out.println("Your second fraction is " + num2 + " / " + denom2);
		}
		//Second Fraction Error Catching
		catch(ArithmeticException ae) {
			System.out.println("Cannot divide by 0.");
			System.out.println(ae.getMessage());
			System.exit(1);
		}
		catch(InputMismatchException input) {
			System.out.println("Incorrect data entry - integer expected");
			System.out.println(input.getMessage());
			System.exit(1);
		}
		
		/**
		 * ------------------------------------------------------------------------------------------- Fraction Operations ------------------------------------------------------------------------------------------------
		 */
		scanner.nextLine();
		
		//Add Operation
		try {
		System.out.println("Do you want to Add? (yes/no):");
		String Add = scanner.nextLine();
		if (Add.equals("yes")){
			int addtop = ( num1 * denom2 + num2*denom1);
			int addbottom = (denom1 * denom2);
			System.out.println(addtop + "/" + addbottom);
		}
		}
		//Add Error Catching
		catch(ArithmeticException ae) {
			System.out.println("Cannot divide by 0.");
			System.out.println(ae.getMessage());
			System.exit(1);
		}
		catch(InputMismatchException input) {
			System.out.println("Incorrect data entry - integer expected");
			System.out.println(input.getMessage());
			System.exit(1);
		}
		
		//Subtract Operation
		try {
		System.out.println("Do you want to Subtract? (yes/no): ");
		String subtract = scanner.nextLine();
		if (subtract.equals("yes")){
			int subtop = ( num1 * denom2 - num2*denom1);
			int subbottom = (denom1 * denom2);
			System.out.println(subtop + "/" + subbottom);
		}
		}
		//Subtract Error Catching
		catch(ArithmeticException ae) {
			System.out.println("Cannot divide by 0.");
			System.out.println(ae.getMessage());
			System.exit(1);
		}
		catch(InputMismatchException input) {
			System.out.println("Incorrect data entry - integer expected");
			System.out.println(input.getMessage());
			System.exit(1);
		}
		
		//Multiply Operation
		try {
		System.out.println("Do you want to Multiply? (yes/no): ");
		String multiply = scanner.nextLine();
		if (multiply.equals("yes")){
			int multop = ( num1 * num2);
			int mulbottom = (denom1 * denom2);
			System.out.println(multop + "/" + mulbottom);
		}
		}
		//Multiply Error Catching
		catch(ArithmeticException ae) {
			System.out.println("Cannot divide by 0.");
			System.out.println(ae.getMessage());
			System.exit(1);
		}
		catch(InputMismatchException input) {
			System.out.println("Incorrect data entry - integer expected");
			System.out.println(input.getMessage());
			System.exit(1);
		}
		
		//Divide Operation
				try {
				System.out.println("Do you want to Divide? (yes/no): ");
				String divide = scanner.nextLine();
				if (divide.equals("yes")){
					int divtop = ( num1 * denom2);
					int divbottom = (num2 * denom1);
					System.out.println(divtop + "/" + divbottom);
				}
				}
				//Divide Error Catching
				catch(ArithmeticException ae) {
					System.out.println("Cannot divide by 0.");
					System.out.println(ae.getMessage());
					System.exit(1);
				}
				catch(InputMismatchException input) {
					System.out.println("Incorrect data entry - integer expected");
					System.out.println(input.getMessage());
					System.exit(1);
				}
		
		//Simplify Operation
		try {
		System.out.println("Do you want to Simplify? (yes/no): ");
		String simplify = scanner.nextLine();
		if (simplify.equals("yes")){
			System.out.println("N/A");
		}
		}
		//Simplify Error Catching
		catch(ArithmeticException ae) {
			System.out.println("Cannot divide by 0.");
			System.out.println(ae.getMessage());
			System.exit(1);
		}
		catch(InputMismatchException input) {
			System.out.println("Incorrect data entry - integer expected");
			System.out.println(input.getMessage());
			System.exit(1);
		}
		//End Program
		System.out.println("Program Ended");
		System.exit(0);

}
	}
