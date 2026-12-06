// ** PLEASE ONLY CHANGE THIS FILE WHERE INDICATED **
// In particular, do not change the names of the OPL variables.

int N = ...;
int L = ...;
int U = ...;
int T = ...;

int P[1..N] = ...;
int E[1..N] = ...;

// Define here your decision variables and
// any other auxiliary OPL variables you need.
// You can run an execute block if needed.

//>>>>>>>>>>>>>>>>

range time = 1..N;

dvar boolean is_on[time];

//<<<<<<<<<<<<<<<<

// You can run an execute block if needed.

minimize sum(i in time) is_on[i] * E[i];

subject to {

	// ensure we have reached profit
    sum(i in time) is_on[i] * P[i] >= T;

    // every U+1 periods must contain at least 1 off period
    forall(i in time : i + U <= N)
      sum(c in i..i+U) is_on[c] <= U;

	// since machine is off before 1 and after N,
	// we divide into starting from 1 in between 2 and N and when there's no space for L

    // starting in period 1 must last at least L periods.
    forall(c in 1..L)
      is_on[c] >= is_on[1];

    // later start must remain on for at least L periods
    forall(i in 2..N : i + L - 1 <= N)
      sum(c in i..i+L-1) is_on[c] >= L * (is_on[i] - is_on[i-1]);
    // with i and i-1 we are enforcing that the first 1 we encounter its following is_on values must all be 1 until L
    // then when is_on[i] = 1 and is_on[i-1] = 1, the right side becomes 0, therefore enforcing nothing extra
    // when is_on[i] = 0 and is_on[i-1] = 1, the right side becomes -L once again enforcing nothing extra

    // There is not enough time for a new run in the final L-1 periods.
    forall(i in 2..N : i + L - 1 > N)
      is_on[i] <= is_on[i-1];
}

// You can run an execute block if needed.

execute {

//>>>>>>>>>>>>>>>>
	var start = 0;
	for (var i = 1; i <= N; i++) {
	  if (is_on.solutionValue[i] && start == 0) {
	    start = i;
	  } else if (!is_on.solutionValue[i] && start != 0) {
	    writeln(start, " ", i - 1);
	    start = 0;
	  }
	}

	if (start != 0) {
	  writeln(start, " ", N);
	}

//<<<<<<<<<<<<<<<<
}
