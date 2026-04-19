function TimetableHelp() {
  return (
    <div className="max-w-5xl mx-auto mt-16 px-4 text-gray-700 dark:text-gray-300">

      {/* SECTION 1 */}
      <div className="mb-12">
        <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">
          How do I create a new timetable?
        </h2>

        <p className="mb-4">
          Follow these steps to create a new time table:
        </p>

        <ol className="list-decimal ml-6 space-y-2">
          <li>Click the <strong>Add Slot</strong> button in the header</li>
          <li>Enter the subject name (required)</li>
          <li>Add an optional description for more details</li>
          <li>Select one or more days of the week</li>
          <li>Set the start and end times using the time pickers, and choose color</li>
          <li>Click <strong>Add Slot</strong> to save</li>
        </ol>

        <p className="mt-4">
          Alternatively, you can click on any empty cell in the timetable grid to quickly add a slot for that specific day and time.
        </p>
      </div>

      {/* SECTION 2 */}
      <div className="mb-12">
        <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">
          Can I customize the timetable title?
        </h2>

        <p className="mb-4">
          Yes, the timetable title is fully editable:
        </p>

        <ol className="list-decimal ml-6 space-y-2">
          <li>Click on the title <strong>"Weekly Schedule"</strong> or Pencil icon beside the timetable heading</li>
          <li>The title will become an editable input field</li>
          <li>Type your new title, and click on <strong>"Save"</strong> button to apply the changes</li>
        </ol>
      </div>

      {/* SECTION 3 */}
      <div className="mb-12">
        <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">
          What export formats are available?
        </h2>

        <p className="mb-4">
          You can export your timetable in multiple formats:
        </p>

        <ul className="list-disc ml-6 space-y-2">
          <li><strong>PNG:</strong> High-quality image of your timetable for sharing or printing</li>
          <li><strong>CSV:</strong> Spreadsheet format with time as rows and days as columns to customize in Excel</li>
          <li><strong>JSON:</strong> Complete data backup that can be imported later</li>
        </ul>

        <p className="mt-4">
          Click the <strong>Download</strong> dropdown in the header to access all export options.
        </p>
      </div>

      {/* SECTION 4 */}
      <div className="mb-20">
        <h2 className="text-2xl font-bold mb-4 text-gray-900 dark:text-white">
          How does data persistence work?
        </h2>

        <p className="mb-4">
          Your timetable data is automatically saved in your browser's local storage:
        </p>

        <ul className="list-disc ml-6 space-y-2">
          <li>All changes are saved to your browser's local storage instantly</li>
          <li>Your timetable will be restored when you revisit the page</li>
          <li>Data persists until you clear your browser data or use the <strong>Clear All</strong> button</li>
          <li>If no saved data exists, a sample timetable is loaded automatically</li>
        </ul>

        <p className="mt-4">
          For backup purposes, export your timetable as JSON and save the file.
        </p>
      </div>

    </div>
  );
}

export default TimetableHelp;
