@feature:walk-layers @workflow:adopt-the-process @uses:workflow-cost
Feature: Each walk is measured where the change can move it

  @rule:the-report-names-the-layer
  Rule: A sample names the layer it was taken in, and the report reads one measure in two layers as two lines, never as one

    Example: the same time, front end and end to end
      Given samples of the checkout walk's load time from the front end and from end to end
      When the comparison runs
      Then the report shows a line for each, naming its layer
